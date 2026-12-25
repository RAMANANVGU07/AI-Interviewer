import httpx

from app.config import settings


class BeyondPresenceError(RuntimeError):
    pass


class BeyondPresenceAdapter:
    api_base = "https://api.bey.dev/v1"
    chat_base = "https://bey.chat"

    def __init__(self):
        self.api_key = settings.beyond_presence_api_key

    def is_available(self) -> bool:
        return bool(self.api_key)

    def _headers(self) -> dict[str, str]:
        if not self.is_available():
            raise BeyondPresenceError("Add BEYOND_PRESENCE_API_KEY to .env and restart the app.")
        return {"x-api-key": self.api_key, "Content-Type": "application/json"}

    @staticmethod
    def _detail(response: httpx.Response) -> str:
        try:
            detail = response.json().get("detail")
            if isinstance(detail, str) and detail:
                return detail
        except ValueError:
            pass
        if response.status_code == 401:
            return "Beyond Presence rejected the API key. Check it in .env and restart the app."
        if response.status_code == 402:
            return "Your Beyond Presence plan or usage limit does not allow this operation."
        if response.status_code == 429:
            return "Beyond Presence has reached its concurrent session limit. Try again later."
        return f"Beyond Presence returned HTTP {response.status_code}."

    async def _get_available_avatar(self) -> dict:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(
                    f"{self.api_base}/avatars",
                    params={"limit": 50},
                    headers=self._headers(),
                )
        except httpx.TimeoutException as exc:
            raise BeyondPresenceError("Timed out while checking Beyond Presence avatars.") from exc
        except httpx.RequestError as exc:
            raise BeyondPresenceError("Could not connect to Beyond Presence.") from exc

        if not response.is_success:
            raise BeyondPresenceError(self._detail(response))
        avatars = response.json().get("data", [])
        available = [avatar for avatar in avatars if avatar.get("status") == "available"]
        if not available:
            raise BeyondPresenceError("No available Beyond Presence avatars were found in your account.")
        return next((avatar for avatar in available if avatar.get("visibility") == "public"), available[0])

    @staticmethod
    def _agent_prompt(role: str, questions: list[dict]) -> str:
        plan = "\n".join(
            f"{index}. [{item.get('category', 'interview')}] {item['question']}"
            for index, item in enumerate(questions, start=1)
        )
        return (
            "You are an AI interviewer conducting interview practice, not hiring. "
            "Be respectful and neutral. Ask exactly one planned question at a time, "
            "in the order below. Do not invent candidate experience, assess protected "
            "traits, give a hiring decision, or ask unrelated questions. After each "
            "answer, briefly acknowledge it and ask the next planned question. Do not "
            "answer for the candidate. When all planned questions are answered, thank "
            "the candidate and say the practice interview is complete.\n\n"
            f"Target role: {role}\n"
            f"Planned questions:\n{plan}"
        )

    async def create_session(self, role: str, questions: list[dict]) -> dict:
        avatar = await self._get_available_avatar()
        payload = {
            "name": "AI Interview Practice",
            "avatar_id": avatar["id"],
            "system_prompt": self._agent_prompt(role, questions),
            "language": "en",
            "greeting": questions[0]["question"],
            "max_session_length_minutes": 30,
        }
        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                response = await client.post(
                    f"{self.api_base}/agents",
                    headers=self._headers(),
                    json=payload,
                )
        except httpx.TimeoutException as exc:
            raise BeyondPresenceError("Timed out while creating the Beyond Presence interviewer.") from exc
        except httpx.RequestError as exc:
            raise BeyondPresenceError("Could not connect to Beyond Presence to create the interviewer.") from exc

        if not response.is_success:
            raise BeyondPresenceError(self._detail(response))
        agent_id = response.json().get("id")
        if not agent_id:
            raise BeyondPresenceError("Beyond Presence created an agent but did not return its ID.")
        return {
            "agent_id": agent_id,
            "avatar_name": avatar.get("name", "Beyond Presence avatar"),
            "url": f"{self.chat_base}/{agent_id}",
        }

    async def get_completed_transcript(self, agent_id: str) -> list[dict]:
        headers = self._headers()
        cursor = None
        conversation = None
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                for _ in range(5):
                    params = {"limit": 50}
                    if cursor:
                        params["cursor"] = cursor
                    response = await client.get(
                        f"{self.api_base}/conversations",
                        params=params,
                        headers=headers,
                    )
                    if not response.is_success:
                        raise BeyondPresenceError(self._detail(response))
                    page = response.json()
                    matches = [
                        item for item in page.get("data", [])
                        if item.get("agent_id") == agent_id
                    ]
                    if matches:
                        conversation = matches[0]
                        break
                    if not page.get("has_more") or not page.get("next_cursor"):
                        break
                    cursor = page["next_cursor"]

                if conversation is None:
                    raise BeyondPresenceError(
                        "No Beyond Presence conversation was found yet. Start the avatar call, finish it, and try again."
                    )
                status = conversation.get("status", {}).get("type")
                if status != "completed":
                    raise BeyondPresenceError(
                        "The avatar call is still active. End the call in the video panel, then generate the report."
                    )
                transcript_response = await client.get(
                    f"{self.api_base}/conversations/{conversation['id']}/messages",
                    headers=headers,
                )
                if not transcript_response.is_success:
                    raise BeyondPresenceError(self._detail(transcript_response))
                messages = transcript_response.json()
        except httpx.TimeoutException as exc:
            raise BeyondPresenceError("Timed out while retrieving the Beyond Presence transcript.") from exc
        except httpx.RequestError as exc:
            raise BeyondPresenceError("Could not connect to Beyond Presence to retrieve the transcript.") from exc

        if not isinstance(messages, list):
            raise BeyondPresenceError("Beyond Presence returned an invalid interview transcript.")
        return messages

    async def end_session(self, session_id: str):
        return {"status": "ended", "session_id": session_id}
