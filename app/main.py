from __future__ import annotations

from http.cookies import SimpleCookie
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.types import ASGIApp, Receive, Scope, Send

from app.api.routes.candidate import router as candidate_router
from app.auth import (
    authenticate_user,
    create_demo_session,
    create_session,
    create_user,
    delete_session,
    get_session_info,
)
from app.db import init_db

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

PUBLIC_PATHS = {
    "/",
    "/login",
    "/signup",
    "/demo",
    "/api/auth/login",
    "/api/auth/signup",
    "/api/auth/logout",
    "/api/auth/me",
}


def _extract_cookie_from_scope(scope: Scope, name: str) -> str | None:
    for raw_name, raw_val in scope.get("headers", []):
        if raw_name == b"cookie":
            jar = SimpleCookie()
            try:
                jar.load(raw_val.decode("latin-1"))
            except Exception:
                continue
            if name in jar:
                return jar[name].value
    return None


def _mount_prefix_from_scope(scope: Scope) -> str:
    return (scope.get("root_path") or "").rstrip("/")


class AuthStateASGIMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path.startswith("/static/") or path in PUBLIC_PATHS:
            await self.app(scope, receive, send)
            return

        if path == "/dashboard" or path == "/api" or path.startswith("/api/"):
            token = _extract_cookie_from_scope(scope, "ai_session")
            session = get_session_info(token)
            if not session:
                if path == "/dashboard":
                    prefix = _mount_prefix_from_scope(scope)
                    response = RedirectResponse(url=f"{prefix}/login", status_code=302)
                else:
                    response = JSONResponse(
                        status_code=401,
                        content={"detail": "Please log in or use demo access."},
                    )
                await response(scope, receive, send)
                return

            state = scope.setdefault("state", {})
            state["owner_scope"] = session["owner_scope"]
            state["demo"] = session["demo"]
            state["user"] = session["user"]

        await self.app(scope, receive, send)


app = FastAPI(title="AI Interviewer")
app.add_middleware(AuthStateASGIMiddleware)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.include_router(candidate_router)


class AuthPayload(BaseModel):
    email: str
    password: str
    name: str | None = None
    remember_me: bool = False


@app.on_event("startup")
def startup() -> None:
    init_db()


def _set_session_cookie(
    response: Response, request: Request, token: str, max_age: int | None
) -> None:
    is_https = (
        request.url.scheme == "https"
        or request.headers.get("x-forwarded-proto") == "https"
    )
    response.set_cookie(
        key="ai_session",
        value=token,
        max_age=max_age,
        httponly=True,
        secure=is_https,
        samesite="lax",
        path="/",
    )


@app.post("/api/auth/signup", status_code=201)
def signup(payload: AuthPayload, request: Request):
    try:
        user = create_user(
            name=payload.name or payload.email.split("@")[0],
            email=payload.email,
            password=payload.password,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    token, max_age = create_session(user["id"], remember_me=payload.remember_me)
    response = JSONResponse(status_code=201, content={"user": user})
    _set_session_cookie(response, request, token, max_age)
    return response


@app.post("/api/auth/login")
def login(payload: AuthPayload, request: Request):
    user = authenticate_user(email=payload.email, password=payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token, max_age = create_session(user["id"], remember_me=payload.remember_me)
    response = JSONResponse(content={"authenticated": True, "demo": False, "user": user})
    _set_session_cookie(response, request, token, max_age)
    return response


@app.post("/api/auth/logout")
def logout(request: Request):
    token = request.cookies.get("ai_session") or _extract_cookie_from_scope(
        request.scope, "ai_session"
    )
    delete_session(token)

    is_https = (
        request.url.scheme == "https"
        or request.headers.get("x-forwarded-proto") == "https"
    )
    response = JSONResponse(content={"ok": True})
    response.delete_cookie(
        key="ai_session",
        path="/",
        secure=is_https,
        httponly=True,
        samesite="lax",
    )
    return response


@app.get("/api/auth/me")
def auth_me(request: Request):
    token = request.cookies.get("ai_session") or _extract_cookie_from_scope(
        request.scope, "ai_session"
    )
    session = get_session_info(token)
    if not session:
        return {"authenticated": False, "demo": False, "user": None}
    return {
        "authenticated": True,
        "demo": session["demo"],
        "user": session["user"],
    }


@app.get("/demo", include_in_schema=False)
def demo(request: Request):
    token, max_age = create_demo_session()
    prefix = _mount_prefix_from_scope(request.scope)
    response = RedirectResponse(url=f"{prefix}/dashboard", status_code=302)
    _set_session_cookie(response, request, token, max_age)
    return response

