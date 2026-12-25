from __future__ import annotations

from fastapi import APIRouter, Request

from app.api.deps import require_owner_scope
from app.api.schemas.interview import AnswerCreate, InterviewCreate
from app.services.interview_manager import InterviewManager

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


@router.post("")
async def create_interview(payload: InterviewCreate, request: Request):
    owner_scope = require_owner_scope(request)
    return await InterviewManager(owner_scope).create(payload)


@router.post("/{session_id}/start")
def start_interview(session_id: str, request: Request):
    owner_scope = require_owner_scope(request)
    return InterviewManager(owner_scope).start(session_id)


@router.post("/{session_id}/answers")
async def submit_answer(session_id: str, payload: AnswerCreate, request: Request):
    owner_scope = require_owner_scope(request)
    return await InterviewManager(owner_scope).submit_answer(session_id, payload)


@router.post("/{session_id}/end")
async def end_interview(session_id: str, request: Request):
    owner_scope = require_owner_scope(request)
    return await InterviewManager(owner_scope).end(session_id)


@router.post("/{session_id}/finish-video")
async def finish_video_interview(session_id: str, request: Request):
    owner_scope = require_owner_scope(request)
    return await InterviewManager(owner_scope).finish_video(session_id)
