from __future__ import annotations

from fastapi import APIRouter, Request

from app.api.deps import require_owner_scope
from app.api.schemas.candidate import CandidateCreate
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("")
def create_candidate(payload: CandidateCreate, request: Request):
    owner_scope = require_owner_scope(request)
    return SessionRepository(owner_scope).create_candidate(
        payload.name,
        payload.target_role,
    )
