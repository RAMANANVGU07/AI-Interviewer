from fastapi import APIRouter, HTTPException, Request
from app.api.schemas.interview import InterviewCreate, AnswerCreate
from app.services.interview_manager import InterviewManager

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


@router.post("")
async def create_interview(payload: InterviewCreate, request: Request):
    try:
        return await InterviewManager(request.state.owner_scope).create(payload)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except RuntimeError as exc:
        raise HTTPException(502, str(exc))


@router.post("/{session_id}/start")
def start_interview(session_id: str, request: Request):
    try:
        return InterviewManager(request.state.owner_scope).start(session_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except RuntimeError as exc:
        raise HTTPException(409, str(exc))


@router.post("/{session_id}/answers")
async def submit_answer(session_id: str, payload: AnswerCreate, request: Request):
    try:
        return await InterviewManager(request.state.owner_scope).submit_answer(session_id, payload)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except RuntimeError as exc:
        raise HTTPException(409, str(exc))


@router.post("/{session_id}/end")
async def end_interview(session_id: str, request: Request):
    try:
        return await InterviewManager(request.state.owner_scope).end(session_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))


@router.post("/{session_id}/video/complete")
async def finish_video_interview(session_id: str, request: Request):
    try:
        return await InterviewManager(request.state.owner_scope).finish_video(session_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except RuntimeError as exc:
        raise HTTPException(409, str(exc))
