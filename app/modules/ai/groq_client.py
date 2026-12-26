import httpx

from app.core.config import settings


class GroqUnavailableError(Exception):
    pass


class GroqClient:
    def generate_response(self, messages: list[dict]) -> str:
        api_key = settings.GROQ_API_KEY.get_secret_value()
        if not api_key:
            raise GroqUnavailableError("Groq is not configured")

        try:
            response = httpx.post(
                settings.GROQ_BASE_URL,
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": settings.GROQ_MODEL, "messages": messages,
                    "temperature": 0.3, "max_completion_tokens": 800,
                },
                timeout=settings.GROQ_TIMEOUT,
            )
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError, ValueError, TypeError) as exc:
            raise GroqUnavailableError("Groq request failed") from exc

        if not isinstance(answer, str) or not answer.strip():
            raise GroqUnavailableError("Groq returned no answer")
        return answer.strip()
