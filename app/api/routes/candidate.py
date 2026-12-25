from fastapi import APIRouter, Request
from app.api.schemas.candidate import CandidateCreate
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("")
def create_candidate(payload: CandidateCreate, request: Request):
    candidate = SessionRepository(request.state.owner_scope).create_candidate(
        payload.name, payload.target_role
    )
    return candidate
