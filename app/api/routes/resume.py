from __future__ import annotations

import httpx
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.api.deps import require_owner_scope
from app.config import settings
from app.models.schemas import ResumeProfile
from app.repositories.session_repository import SessionRepository
from app.resume_parser import extract_pdf_text
from app.services.ats_evaluator import evaluate_resume_ats
from app.services.resume_analyzer import analyze_resume, fallback_profile

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("/analyze")
async def analyze_resume_for_dashboard(
    request: Request,
    candidate_id: str = Form(...),
    file: UploadFile = File(...),
):
    owner_scope = require_owner_scope(request)
    repository = SessionRepository(owner_scope)
    try:
        role = repository.get_candidate_role_by_candidate(candidate_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Candidate was not found.") from exc

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resume files are accepted.")
    data = await file.read()
    if len(data) > settings.max_resume_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"Resume exceeds the {settings.max_resume_size_mb} MB size limit.",
        )
    try:
        text = extract_pdf_text(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        profile = await analyze_resume(text, role)
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504, detail="Resume analysis timed out. Please try again."
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the resume analysis service. Please try again.",
        ) from exc

    resume = repository.create_resume(candidate_id, text, profile)
    return {
        **resume,
        "profile": profile.model_dump(),
        "ats_assessment": evaluate_resume_ats(text, role, profile),
    }


@router.post("")
async def upload_resume(
    request: Request,
    candidate_id: str = Form(...),
    file: UploadFile = File(...),
):
    owner_scope = require_owner_scope(request)
    repository = SessionRepository(owner_scope)

    data = await file.read()
    text = extract_pdf_text(data)
    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from resume.")

    role = repository.get_candidate_role_by_candidate(candidate_id)
    try:
        profile: ResumeProfile = await analyze_resume(text, role)
    except Exception:
        profile = fallback_profile(text)

    return repository.create_resume(
        candidate_id=candidate_id,
        text=text,
        profile=profile,
    )

