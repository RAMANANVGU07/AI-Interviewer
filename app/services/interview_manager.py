import datetime
import json
from app.api.schemas.interview import InterviewCreate, AnswerCreate
from app.repositories.session_repository import SessionRepository
from app.integrations.beyond_presence import BeyondPresenceAdapter
from app.services.question_generator import generate_questions
from app.services.answer_evaluator import evaluate_answer


class InterviewManager:
    def __init__(self, owner_scope: str | None = None):
        self.repo = SessionRepository(owner_scope)

    async def create(self, payload: InterviewCreate) -> dict:
        if payload.mode not in {"text", "video"}:
            raise RuntimeError("Mode must be text or video.")
        role = self.repo.get_candidate_role_by_candidate(payload.candidate_id)
        profile = self.repo.get_resume_profile(payload.resume_id)
        questions = await generate_questions(role, profile, payload.question_count, payload.categories)
        provider_session = None
        if payload.mode == "video":
            provider_session = await BeyondPresenceAdapter().create_session(role, questions)
        session_id = self.repo.create_interview(
            payload.candidate_id,
            payload.resume_id,
            payload.mode,
            payload.question_count,
            questions,
            provider_session["agent_id"] if provider_session else None,
            self.repo.owner_scope,
        )
        response = {"session_id": session_id, "status": "CONFIGURED", "question_count": len(questions)}
        if provider_session:
            response["video"] = {
                "url": provider_session["url"],
                "avatar_name": provider_session["avatar_name"],
            }
        return response

    def start(self, session_id: str) -> dict:
        row = self.repo.get_interview(session_id)
        if row["status"] not in {"CONFIGURED", "QUESTION_READY", "WAITING_FOR_ANSWER"}:
            raise RuntimeError("Interview cannot be started from this state.")
        questions = json.loads(row["questions_json"])
        index = row["current_question_index"]
        self.repo.set_status(session_id, "WAITING_FOR_ANSWER", index)
        response = {
            "status": "WAITING_FOR_ANSWER",
            "question": questions[index],
            "progress": {"answered": index, "total": len(questions)},
        }
        if row["mode"] == "video":
            if not row.get("beyond_agent_id"):
                raise RuntimeError("This video interview has no Beyond Presence agent. Create a new interview.")
            response["mode"] = "video"
            response["agent_id"] = row["beyond_agent_id"]
            response["video_url"] = f"{BeyondPresenceAdapter.chat_base}/{row['beyond_agent_id']}"
        return response

    async def submit_answer(self, session_id: str, payload: AnswerCreate) -> dict:
        row = self.repo.get_interview(session_id)
        if row["status"] != "WAITING_FOR_ANSWER":
            raise RuntimeError("The interview is not waiting for an answer.")
        questions = json.loads(row["questions_json"])
        turns = json.loads(row["turns_json"])
        index = row["current_question_index"]
        question = questions[index]
        if payload.question_id != question["id"]:
            raise RuntimeError("This answer does not match the current question.")
        if any(turn["question_id"] == payload.question_id for turn in turns):
            raise RuntimeError("This answer has already been submitted.")

        self.repo.set_status(session_id, "PROCESSING_ANSWER")
        role = self.repo.get_candidate_role(session_id)
        feedback = await evaluate_answer(role, question, payload.answer.strip())
        turns.append({
            "turn_id": f"turn_{len(turns) + 1:03d}",
            "question_id": question["id"],
            "question_text": question["question"],
            "answer_text": payload.answer.strip(),
            "feedback": feedback,
            "created_at": datetime.datetime.utcnow().isoformat(),
        })
        next_index = index + 1
        if next_index >= len(questions):
            self.repo.set_status(session_id, "EVALUATING", next_index, turns)
            result = await self._build_result(session_id, turns)
            return {"status": "complete", "acknowledgement": "Thank you. Your final answer has been recorded.", "progress": {"answered": len(turns), "total": len(questions)}, "result": result}
        self.repo.set_status(session_id, "QUESTION_READY", next_index, turns)
        return {
            "status": "continue",
            "acknowledgement": "Thank you. That answer has been recorded.",
            "next_question": questions[next_index],
            "progress": {"answered": len(turns), "total": len(questions)},
        }

    async def end(self, session_id: str) -> dict:
        row = self.repo.get_interview(session_id)
        turns = json.loads(row["turns_json"])
        if turns:
            result = await self._build_result(session_id, turns)
            result["incomplete"] = len(turns) < row["question_count"]
            self.repo.save_result(session_id, "CANCELLED", result)
        else:
            result = {
                "incomplete": True,
                "overall_score": None,
                "category_scores": {},
                "strengths": [],
                "improvements": ["Complete at least one answer to receive more useful feedback."],
                "suggested_practice": [],
                "disclaimer": "AI-generated practice estimate; not a hiring decision.",
                "turns": [],
            }
            self.repo.save_result(session_id, "CANCELLED", result)
        return {"status": "cancelled", "result": result}

    async def finish_video(self, session_id: str) -> dict:
        row = self.repo.get_interview(session_id)
        if row["mode"] != "video" or not row.get("beyond_agent_id"):
            raise RuntimeError("This is not a configured Beyond Presence video interview.")
        messages = await BeyondPresenceAdapter().get_completed_transcript(row["beyond_agent_id"])
        questions = json.loads(row["questions_json"])
        answers = self._group_video_answers(messages, questions)
        if not answers:
            raise RuntimeError("The completed video call contains no candidate answers to score.")

        turns = []
        role = self.repo.get_candidate_role(session_id)
        for index, answer in enumerate(answers[:len(questions)]):
            question = questions[index]
            feedback = await evaluate_answer(role, question, answer)
            turns.append({
                "turn_id": f"turn_{index + 1:03d}",
                "question_id": question["id"],
                "question_text": question["question"],
                "answer_text": answer,
                "feedback": feedback,
                "created_at": datetime.datetime.utcnow().isoformat(),
            })

        result = await self._build_result(
            session_id,
            turns,
            status="COMPLETED" if len(turns) == len(questions) else "CANCELLED",
        )
        result["incomplete"] = len(turns) < len(questions)
        if result["incomplete"]:
            self.repo.save_result(session_id, "CANCELLED", result)
        return {"status": "complete", "result": result}

    @staticmethod
    def _group_video_answers(messages: list[dict], questions: list[dict]) -> list[str]:
        answers = []
        pending = []
        question_index = 0
        for item in messages:
            if item.get("sender") == "user":
                message = item.get("message")
                if isinstance(message, str) and message.strip():
                    pending.append(message.strip())
                continue
            if item.get("sender") != "ai" or not pending:
                continue
            message = item.get("message", "").casefold()
            next_index = question_index + 1
            if next_index < len(questions) and questions[next_index]["question"].casefold() in message:
                answers.append(" ".join(pending))
                pending = []
                question_index += 1
        if pending and question_index < len(questions):
            answers.append(" ".join(pending))
        return answers

    async def _build_result(self, session_id: str, turns: list[dict], status: str = "COMPLETED") -> dict:
        totals = {"technical_knowledge": [], "role_relevance": [], "problem_solving": [], "communication": []}
        for turn in turns:
            scores = turn["feedback"]["scores"]
            totals["technical_knowledge"].append(scores["technical_accuracy"] * 20)
            totals["role_relevance"].append(scores["relevance"] * 20)
            totals["problem_solving"].append(scores["depth"] * 20)
            totals["communication"].append(scores["communication"] * 20)
        category_scores = {key: round(sum(values) / len(values)) if values else 0 for key, values in totals.items()}
        overall = round(sum(turn["feedback"]["question_score"] for turn in turns) / len(turns)) if turns else 0
        strengths = list(dict.fromkeys(s for turn in turns for s in turn["feedback"].get("strengths", [])))[:4]
        improvements = list(dict.fromkeys(s for turn in turns for s in turn["feedback"].get("missing_points", [])))[:4]
        result = {
            "overall_score": overall,
            "category_scores": category_scores,
            "strengths": strengths or ["You completed the interview and provided a complete set of responses."],
            "improvements": improvements or ["Add specific examples and measurable outcomes to future answers."],
            "suggested_practice": ["Rehearse each answer using Situation, Action, Result.", "Prepare 2-3 concise project examples."],
            "turns": turns,
            "disclaimer": "AI-generated practice estimate; not a hiring decision.",
        }
        self.repo.save_result(session_id, status, result)
        return result
