
import sys
from pathlib import Path

# Add the project root to Python's import path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.api.routes.candidate import router as candidate_router
from app.api.routes.resume import router as resume_router
from app.api.routes.interview import router as interview_router
from app.api.routes.results import router as results_router

from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.api.routes.candidate import router as candidate_router
from app.api.routes.resume import router as resume_router
from app.api.routes.interview import router as interview_router
from app.api.routes.results import router as results_router
from app.auth import (
    authenticate_user,
    create_demo_session,
    create_session,
    create_user,
    delete_session,
    get_session_info,
)
from app.models.schemas import LoginRequest, SignupRequest


BASE_DIR = Path(__file__).resolve().parent.parent
app = FastAPI(
    title="AI Interviewer",
    description="Resume-aware practice interview platform",
    version="1.0",
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.middleware("http")
async def require_authentication(request: Request, call_next):
    path = request.url.path
    public_paths = {
        "/",
        "/login",
        "/signup",
        "/demo",
        "/api/auth/login",
        "/api/auth/signup",
        "/api/auth/logout",
        "/api/auth/me",
    }
    if path.startswith("/static/") or path in public_paths:
        return await call_next(request)
    if path == "/dashboard" or path == "/api" or path.startswith("/api/"):
        session = get_session_info(request.cookies.get("ai_session"))
        if not session:
            if path == "/dashboard":
                return RedirectResponse(url="/login", status_code=302)
            return JSONResponse(status_code=401, content={"detail": "Please log in or use demo access."})
        request.state.owner_scope = session["owner_scope"]
        request.state.demo = session["demo"]
        request.state.user = session["user"]
    return await call_next(request)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", include_in_schema=False)
def landing():
    return FileResponse(BASE_DIR / "static" / "landing.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/login", include_in_schema=False)
def login_page():
    return FileResponse(BASE_DIR / "static" / "auth.html")


@app.get("/signup", include_in_schema=False)
def signup_page():
    return FileResponse(BASE_DIR / "static" / "auth.html")


def _set_session_cookie(response: Response, request: Request, token: str, max_age: int | None):
    response.set_cookie(
        "ai_session",
        token,
        max_age=max_age,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )


@app.post("/api/auth/signup", status_code=201)
def signup(payload: SignupRequest, request: Request):
    try:
        user = create_user(payload.name, payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    token, max_age = create_session(user["id"])
    response = JSONResponse(status_code=201, content={"user": user})
    _set_session_cookie(response, request, token, max_age)
    return response


@app.post("/api/auth/login")
def login(payload: LoginRequest, request: Request):
    user = authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    token, max_age = create_session(user["id"], payload.remember_me)
    response = JSONResponse(content={"user": user})
    _set_session_cookie(response, request, token, max_age)
    return response


@app.post("/api/auth/logout")
def logout(request: Request):
    delete_session(request.cookies.get("ai_session"))
    response = JSONResponse(content={"ok": True})
    response.delete_cookie(
        "ai_session",
        path="/",
        secure=request.url.scheme == "https",
        httponly=True,
        samesite="lax",
    )
    return response


@app.get("/api/auth/me")
def auth_me(request: Request):
    session = get_session_info(request.cookies.get("ai_session"))
    if not session:
        return {"authenticated": False, "demo": False, "user": None}
    return {"authenticated": True, "demo": session["demo"], "user": session["user"]}


@app.get("/demo", include_in_schema=False)
def demo(request: Request):
    token, max_age = create_demo_session()
    response = RedirectResponse(url="/dashboard", status_code=302)
    _set_session_cookie(response, request, token, max_age)
    return response


app.include_router(candidate_router)
app.include_router(resume_router)
app.include_router(interview_router)
app.include_router(results_router)
