from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.api.deps import require_owner_scope
from app.models.schemas import ResumeProfile
from app.repositories.session_repository import SessionRepository
from app.resume_parser import extract_pdf_text
from app.services.resume_analyzer import analyze_resume, fallback_profile

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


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

