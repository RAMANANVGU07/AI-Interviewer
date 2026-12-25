from __future__ import annotations

from fastapi import HTTPException, Request

from app.auth import get_session_info


def resolve_owner_scope(request: Request) -> str | None:
    owner_scope = getattr(request.state, "owner_scope", None)
    if owner_scope:
        return owner_scope

    token = request.cookies.get("ai_session")
    if not token:
        raw_cookie = request.headers.get("cookie", "")
        for part in raw_cookie.split(";"):
            name, _, value = part.strip().partition("=")
            if name == "ai_session" and value:
                token = value
                break

    session = get_session_info(token)
    if not session:
        return None

    request.state.owner_scope = session["owner_scope"]
    request.state.demo = session["demo"]
    request.state.user = session["user"]
    return session["owner_scope"]


def require_owner_scope(request: Request) -> str:
    owner_scope = resolve_owner_scope(request)
    if not owner_scope:
        raise HTTPException(status_code=401, detail="Please log in or use demo access.")
    return owner_scope
