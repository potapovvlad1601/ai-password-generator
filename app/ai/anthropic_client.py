import asyncio
import logging

import httpx

from app.ai.base import BaseAIClient
from app.core.config import settings
from app.core.exceptions import AIServiceError

logger = logging.getLogger(__name__)


class AnthropicClient(BaseAIClient):
    API_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    MAX_TOKENS = 600
    MAX_ATTEMPTS = 3
    RETRY_STATUSES = frozenset({429, 500, 502, 503, 529})

    def __init__(self):
        self.api_key = settings.get_anthropic_api_key()
        self.model = settings.anthropic_model
        self.timeout = settings.anthropic_timeout

    async def generate_response(self, prompt: str, system: str | None = None) -> str:
        if not prompt.strip():
            raise AIServiceError("Prompt must not be empty.")

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json",
        }

        payload: dict = {
            "model": self.model,
            "max_tokens": self.MAX_TOKENS,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            payload["system"] = system

        data = await self._post_with_retry(headers, payload)

        text = "".join(
            block.get("text", "")
            for block in data.get("content", [])
            if block.get("type") == "text"
        )

        if not text.strip():
            raise AIServiceError(
                "Anthropic API returned a response without text content."
            )

        if data.get("stop_reason") == "max_tokens":
            logger.warning("AI response was truncated (max_tokens reached).")

        return text

    async def _post_with_retry(self, headers: dict, payload: dict) -> dict:
        last_error: AIServiceError | None = None

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(1, self.MAX_ATTEMPTS + 1):
                try:
                    response = await client.post(
                        self.API_URL,
                        headers=headers,
                        json=payload,
                    )
                    response.raise_for_status()
                    return response.json()

                except httpx.HTTPStatusError as error:
                    status = error.response.status_code
                    # Тело ответа содержит причину; ключ в нём не отображается.
                    logger.error(
                        "Anthropic API error %s: %s",
                        status,
                        error.response.text[:500],
                    )
                    last_error = AIServiceError(
                        f"Anthropic API returned HTTP {status}."
                    )
                    last_error.__cause__ = error
                    if status not in self.RETRY_STATUSES:
                        raise last_error from error

                except httpx.RequestError as error:
                    last_error = AIServiceError(
                        "Could not connect to Anthropic API."
                    )
                    last_error.__cause__ = error

                except ValueError as error:  # невалидный JSON
                    raise AIServiceError(
                        "Anthropic API returned invalid JSON."
                    ) from error

                if attempt < self.MAX_ATTEMPTS:
                    delay = 2 ** (attempt - 1)  # 1 с, 2 с
                    logger.warning(
                        "Retrying Anthropic request in %ss (attempt %d/%d)",
                        delay,
                        attempt,
                        self.MAX_ATTEMPTS,
                    )
                    await asyncio.sleep(delay)

        raise last_error or AIServiceError("Anthropic request failed.")