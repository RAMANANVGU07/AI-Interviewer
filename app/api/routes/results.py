from __future__ import annotations

from fastapi import APIRouter, Request

from app.api.deps import require_owner_scope
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix="/api/results", tags=["results"])


@router.get("/{session_id}/state")
def get_interview_state(session_id: str, request: Request):
    owner_scope = require_owner_scope(request)
    return SessionRepository(owner_scope).get_interview_state(session_id)


@router.get("/{session_id}")
def get_results(session_id: str, request: Request):
    owner_scope = require_owner_scope(request)
    return SessionRepository(owner_scope).get_results(session_id)
