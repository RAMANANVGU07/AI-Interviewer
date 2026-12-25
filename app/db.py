import json
import hashlib
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any


DB_PATH = Path(__file__).resolve().parent.parent / "ai_interviewer.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active'
        );
        CREATE TABLE IF NOT EXISTS auth_sessions (
            token_hash TEXT PRIMARY KEY,
            user_id TEXT,
            owner_scope TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_demo INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS candidates (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, target_role TEXT NOT NULL,
            created_at TEXT NOT NULL, owner_scope TEXT
        );
        CREATE TABLE IF NOT EXISTS resumes (
            id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL, extracted_text TEXT, profile_json TEXT,
            created_at TEXT NOT NULL, owner_scope TEXT
        );
        CREATE TABLE IF NOT EXISTS interviews (
            id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL, resume_id TEXT NOT NULL,
            mode TEXT NOT NULL, status TEXT NOT NULL, question_count INTEGER NOT NULL,
            current_question_index INTEGER NOT NULL DEFAULT 0,
            questions_json TEXT NOT NULL, turns_json TEXT NOT NULL,
            result_json TEXT, created_at TEXT NOT NULL, completed_at TEXT, owner_scope TEXT,
            beyond_agent_id TEXT
        );
        """)

        user_columns = {row["name"] for row in conn.execute("PRAGMA table_info(users)")}
        if "status" not in user_columns:
            conn.execute("ALTER TABLE users ADD COLUMN status TEXT NOT NULL DEFAULT 'active'")
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS users_email_unique ON users(email COLLATE NOCASE)"
        )

        session_columns = {row["name"] for row in conn.execute("PRAGMA table_info(auth_sessions)")}
        if "token_hash" not in session_columns:
            legacy_rows = conn.execute(
                "SELECT token, user_id, expires_at, created_at FROM auth_sessions"
            ).fetchall()
            conn.execute("ALTER TABLE auth_sessions RENAME TO auth_sessions_legacy")
            conn.execute("""
                CREATE TABLE auth_sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT,
                    owner_scope TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    is_demo INTEGER NOT NULL DEFAULT 0
                )
            """)
            for row in legacy_rows:
                token_hash = hashlib.sha256(row["token"].encode("utf-8")).hexdigest()
                conn.execute(
                    "INSERT INTO auth_sessions (token_hash, user_id, owner_scope, expires_at, created_at, is_demo) VALUES (?, ?, ?, ?, ?, 0)",
                    (token_hash, row["user_id"], f"user:{row['user_id']}", row["expires_at"], row["created_at"]),
                )
            conn.execute("DROP TABLE auth_sessions_legacy")
        else:
            if "owner_scope" not in session_columns:
                conn.execute("ALTER TABLE auth_sessions ADD COLUMN owner_scope TEXT NOT NULL DEFAULT ''")
            if "is_demo" not in session_columns:
                conn.execute("ALTER TABLE auth_sessions ADD COLUMN is_demo INTEGER NOT NULL DEFAULT 0")
            conn.execute(
                "UPDATE auth_sessions SET owner_scope = CASE WHEN is_demo = 1 THEN 'demo:' || token_hash ELSE 'user:' || user_id END WHERE owner_scope = ''"
            )

        for table in ("candidates", "resumes", "interviews"):
            columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
            if "owner_scope" not in columns:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN owner_scope TEXT")

        conn.execute("CREATE INDEX IF NOT EXISTS candidates_owner_idx ON candidates(owner_scope)")
        conn.execute("CREATE INDEX IF NOT EXISTS resumes_owner_idx ON resumes(owner_scope)")
        conn.execute("CREATE INDEX IF NOT EXISTS interviews_owner_idx ON interviews(owner_scope)")
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(interviews)")}
        if "beyond_agent_id" not in columns:
            conn.execute("ALTER TABLE interviews ADD COLUMN beyond_agent_id TEXT")


@contextmanager
def db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"
