from fastapi import APIRouter, HTTPException, Request
from app.repositories.session_repository import SessionRepository

router = APIRouter(prefix="/api/interviews", tags=["results"])


@router.get("/{session_id}")
def get_interview_state(session_id: str, request: Request):
    try:
        return SessionRepository(request.state.owner_scope).get_interview_state(session_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))


@router.get("/{session_id}/results")
def get_results(session_id: str, request: Request):
    try:
        return SessionRepository(request.state.owner_scope).get_results(session_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except RuntimeError as exc:
        raise HTTPException(409, str(exc))
