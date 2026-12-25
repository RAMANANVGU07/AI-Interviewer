import datetime
import json
from app.db import db, new_id
from app.api.schemas.resume import ResumeProfile


class SessionRepository:
    def __init__(self, owner_scope: str | None = None):
        self.owner_scope = owner_scope

    def create_candidate(self, name: str, target_role: str) -> dict:
        candidate_id = new_id("cand")
        with db() as conn:
            conn.execute(
                "INSERT INTO candidates (id,name,target_role,created_at,owner_scope) VALUES (?,?,?,?,?)",
                (candidate_id, name.strip(), target_role.strip(), datetime.datetime.now(datetime.timezone.utc).isoformat(), self.owner_scope),
            )
        return {"candidate_id": candidate_id, "name": name.strip(), "target_role": target_role.strip()}

    def create_resume(self, candidate_id: str, text: str, profile: ResumeProfile) -> dict:
        resume_id = new_id("resume")
        with db() as conn:
            conn.execute(
                "INSERT INTO resumes (id,candidate_id,extracted_text,profile_json,created_at,owner_scope) VALUES (?,?,?,?,?,?)",
                (resume_id, candidate_id, text, profile.model_dump_json(), datetime.datetime.now(datetime.timezone.utc).isoformat(), self.owner_scope),
            )
        return {"resume_id": resume_id}

    def create_interview(
        self,
        candidate_id: str,
        resume_id: str,
        mode: str,
        count: int,
        questions: list[dict],
        beyond_agent_id: str | None = None,
        owner_scope: str | None = None,
    ) -> str:
        session_id = new_id("session")
        scope = owner_scope if owner_scope is not None else self.owner_scope
        with db() as conn:
            conn.execute(
                "INSERT INTO interviews (id,candidate_id,resume_id,mode,status,question_count,current_question_index,questions_json,turns_json,created_at,beyond_agent_id,owner_scope) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (session_id, candidate_id, resume_id, mode, "CONFIGURED", count, 0,
                 json.dumps(questions), "[]", datetime.datetime.now(datetime.timezone.utc).isoformat(), beyond_agent_id, scope),
            )
        return session_id

    def get_interview(self, session_id: str) -> dict:
        with db() as conn:
            if self.owner_scope is None:
                row = conn.execute("SELECT * FROM interviews WHERE id=?", (session_id,)).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM interviews WHERE id=? AND owner_scope=?",
                    (session_id, self.owner_scope),
                ).fetchone()
        if not row:
            raise LookupError("Interview session was not found.")
        return dict(row)

    def get_candidate_role(self, session_id: str) -> str:
        with db() as conn:
            query = "SELECT c.target_role FROM candidates c JOIN interviews i ON i.candidate_id=c.id WHERE i.id=?"
            params = [session_id]
            if self.owner_scope is not None:
                query += " AND i.owner_scope=? AND c.owner_scope=?"
                params.extend((self.owner_scope, self.owner_scope))
            row = conn.execute(query, params).fetchone()
        return row["target_role"] if row else ""

    def get_resume_profile(self, resume_id: str) -> ResumeProfile:
        with db() as conn:
            if self.owner_scope is None:
                row = conn.execute("SELECT profile_json FROM resumes WHERE id=?", (resume_id,)).fetchone()
            else:
                row = conn.execute(
                    "SELECT profile_json FROM resumes WHERE id=? AND owner_scope=?",
                    (resume_id, self.owner_scope),
                ).fetchone()
        if not row:
            raise LookupError("Resume was not found.")
        return ResumeProfile.model_validate_json(row["profile_json"])

    def get_candidate_role_by_candidate(self, candidate_id: str) -> str:
        with db() as conn:
            if self.owner_scope is None:
                row = conn.execute("SELECT target_role FROM candidates WHERE id=?", (candidate_id,)).fetchone()
            else:
                row = conn.execute(
                    "SELECT target_role FROM candidates WHERE id=? AND owner_scope=?",
                    (candidate_id, self.owner_scope),
                ).fetchone()
        if not row:
            raise LookupError("Candidate was not found.")
        return row["target_role"]

    def set_status(self, session_id: str, status: str, index: int | None = None, turns: list[dict] | None = None) -> None:
        with db() as conn:
            owner_clause = " AND owner_scope=?" if self.owner_scope is not None else ""
            owner_params = (self.owner_scope,) if self.owner_scope is not None else ()
            if index is not None and turns is not None:
                conn.execute(
                    f"UPDATE interviews SET status=?,current_question_index=?,turns_json=? WHERE id=?{owner_clause}",
                    (status, index, json.dumps(turns), session_id, *owner_params),
                )
            elif index is not None:
                conn.execute(
                    f"UPDATE interviews SET status=?,current_question_index=? WHERE id=?{owner_clause}",
                    (status, index, session_id, *owner_params),
                )
            else:
                conn.execute(
                    f"UPDATE interviews SET status=? WHERE id=?{owner_clause}",
                    (status, session_id, *owner_params),
                )

    def save_result(self, session_id: str, status: str, result: dict) -> None:
        with db() as conn:
            owner_clause = " AND owner_scope=?" if self.owner_scope is not None else ""
            owner_params = (self.owner_scope,) if self.owner_scope is not None else ()
            conn.execute(
                f"UPDATE interviews SET status=?,result_json=?,completed_at=? WHERE id=?{owner_clause}",
                (status, json.dumps(result), datetime.datetime.now(datetime.timezone.utc).isoformat(), session_id, *owner_params),
            )

    def get_interview_state(self, session_id: str) -> dict:
        row = self.get_interview(session_id)
        questions = json.loads(row["questions_json"])
        turns = json.loads(row["turns_json"])
        index = row["current_question_index"]
        return {
            "session_id": session_id,
            "status": row["status"],
            "mode": row["mode"],
            "progress": {"answered": len(turns), "total": row["question_count"]},
            "current_question": questions[index] if index < len(questions) else None,
        }

    def get_results(self, session_id: str) -> dict:
        row = self.get_interview(session_id)
        if row["status"] not in {"COMPLETED", "CANCELLED"}:
            raise RuntimeError("Interview has not been completed.")
        return json.loads(row["result_json"])
