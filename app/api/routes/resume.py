from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
import httpx
from app.config import settings
from app.resume_parser import extract_pdf_text
from app.services.ats_evaluator import evaluate_resume_ats
from app.services.resume_analyzer import analyze_resume
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix="/api/resumes", tags=["resume"])


@router.post("/analyze")
async def analyze_resume_endpoint(
    request: Request,
    candidate_id: str = Form(...),
    role: str = Form(...),
    file: UploadFile = File(...),
):
    repository = SessionRepository(request.state.owner_scope)
    try:
        repository.get_candidate_role_by_candidate(candidate_id)
    except LookupError as exc:
        raise HTTPException(404, "Candidate was not found.") from exc
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF resume files are accepted.")
    data = await file.read()
    if len(data) > settings.max_resume_size_mb * 1024 * 1024:
        raise HTTPException(400, f"Resume exceeds the {settings.max_resume_size_mb} MB size limit.")
    try:
        text = extract_pdf_text(data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    try:
        profile = await analyze_resume(text, role)
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Resume analysis timed out. Please try again.") from exc
    except httpx.RequestError as exc:
        raise HTTPException(502, "Could not connect to the resume analysis service. Please try again.") from exc
    resume = repository.create_resume(candidate_id, text, profile)
    return {
        "resume_id": resume["resume_id"],
        "profile": profile.model_dump(),
        "ats_assessment": evaluate_resume_ats(text, role, profile),
    }
