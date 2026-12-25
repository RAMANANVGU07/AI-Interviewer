import json
import re
from typing import Any
import httpx
from app.config import settings


class GroqService:
    url = "https://api.groq.com/openai/v1/chat/completions"

    async def complete_json(self, system: str, user: str, schema_hint: str) -> Any:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")
        payload = {
            "model": settings.groq_model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": f"{user}\n\nReturn valid JSON matching: {schema_hint}"},
            ],
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.url,
                headers={"Authorization": f"Bearer {settings.groq_api_key}", "Content-Type": "application/json"},
                json=payload,
            )
        if response.status_code == 429:
            raise RuntimeError("Groq rate limit reached. Please wait and retry.")
        if response.status_code >= 400:
            raise RuntimeError("Groq request failed. Please retry.")
        try:
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as exc:
            raise RuntimeError("Groq returned invalid JSON.") from exc


groq = GroqService()
