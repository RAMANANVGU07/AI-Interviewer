import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.db import db, new_id


PASSWORD_HASHER = PasswordHasher()
SESSION_HOURS = 12
REMEMBER_DAYS = 30
DEMO_HOURS = 1
_LEGACY_PBKDF2_ITERATIONS = 200_000


def hash_password(password: str) -> str:
    return PASSWORD_HASHER.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            algorithm, iterations_text, salt, expected = stored_hash.split("$", 3)
            iterations = int(iterations_text)
            if algorithm != "pbkdf2_sha256" or not 1 <= iterations <= 1_000_000:
                return False
            digest = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations
            )
            return hmac.compare_digest(digest.hex(), expected)
        except (TypeError, ValueError):
            return False
    try:
        return PASSWORD_HASHER.verify(stored_hash, password)
    except (InvalidHashError, VerificationError, TypeError):
        return False


def create_user(name: str, email: str, password: str) -> dict:
    normalized_name = name.strip()
    normalized_email = email.strip().lower()
    user_id = new_id("user")
    created_at = datetime.now(timezone.utc).isoformat()
    password_hash = hash_password(password)
    with db() as conn:
        try:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash, created_at, status) VALUES (?, ?, ?, ?, ?, 'active')",
                (user_id, normalized_name, normalized_email, password_hash, created_at),
            )
        except sqlite3.IntegrityError as exc:
            if "unique" in str(exc).casefold():
                raise ValueError("An account with this email already exists.") from exc
            raise
    return {"id": user_id, "name": normalized_name, "email": normalized_email}


def authenticate_user(email: str, password: str) -> dict | None:
    normalized_email = email.strip().lower()
    with db() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ? COLLATE NOCASE AND status = 'active'",
            (normalized_email,),
        ).fetchone()
        if not row or not verify_password(password, row["password_hash"]):
            return None
        if row["password_hash"].startswith("pbkdf2_sha256$"):
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (hash_password(password), row["id"]),
            )
    return {"id": row["id"], "name": row["name"], "email": row["email"]}


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(user_id: str, remember_me: bool = False) -> tuple[str, int | None]:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    if remember_me:
        max_age = REMEMBER_DAYS * 24 * 60 * 60
        expires_at = now + timedelta(seconds=max_age)
    else:
        max_age = None
        expires_at = now + timedelta(hours=SESSION_HOURS)
    with db() as conn:
        conn.execute(
            "INSERT INTO auth_sessions (token_hash, user_id, owner_scope, expires_at, created_at, is_demo) VALUES (?, ?, ?, ?, ?, 0)",
            (_token_hash(token), user_id, f"user:{user_id}", expires_at.isoformat(), now.isoformat()),
        )
    return token, max_age


def create_demo_session() -> tuple[str, int]:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    max_age = DEMO_HOURS * 60 * 60
    scope_id = new_id("demo")
    with db() as conn:
        conn.execute(
            "INSERT INTO auth_sessions (token_hash, user_id, owner_scope, expires_at, created_at, is_demo) VALUES (?, NULL, ?, ?, ?, 1)",
            (_token_hash(token), f"demo:{scope_id}", (now + timedelta(seconds=max_age)).isoformat(), now.isoformat()),
        )
    return token, max_age


def get_session_info(token: str | None) -> dict | None:
    if not token:
        return None
    token_hash = _token_hash(token)
    with db() as conn:
        row = conn.execute(
            "SELECT s.user_id, s.owner_scope, s.expires_at, s.is_demo, u.name, u.email, u.status "
            "FROM auth_sessions s LEFT JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?",
            (token_hash,),
        ).fetchone()
    if not row:
        return None
    try:
        expires_at = datetime.fromisoformat(row["expires_at"])
    except ValueError:
        delete_session(token)
        return None
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        delete_session(token)
        return None
    if not row["is_demo"] and row["status"] != "active":
        delete_session(token)
        return None
    return {
        "user": (
            {"id": row["user_id"], "name": row["name"], "email": row["email"]}
            if not row["is_demo"]
            else None
        ),
        "demo": bool(row["is_demo"]),
        "owner_scope": row["owner_scope"],
    }


def valid_session(token: str | None) -> bool:
    return get_session_info(token) is not None


def delete_session(token: str | None) -> None:
    if not token:
        return
    with db() as conn:
        conn.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (_token_hash(token),))
