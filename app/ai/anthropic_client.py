import logging

import anthropic
from anthropic import AsyncAnthropic

from app.ai.base import BaseAIClient
from app.core.config import settings
from app.core.exceptions import AIServiceError

logger = logging.getLogger(__name__)


class AnthropicClient(BaseAIClient):
    MAX_TOKENS = 600
    # SDK сам делает повторы с экспоненциальной паузой для 408, 409, 429, 5xx и сетевых ошибок.
    MAX_RETRIES = 3

    def __init__(self):
        self.model = settings.anthropic_model
        self.client = AsyncAnthropic(
            api_key=settings.get_anthropic_api_key(),
            timeout=settings.anthropic_timeout,
            max_retries=self.MAX_RETRIES,
        )

    async def generate_response(self, prompt: str, system: str | None = None) -> str:
        if not prompt.strip():
            raise AIServiceError("Prompt must not be empty.")

        request: dict = {
            "model": self.model,
            "max_tokens": self.MAX_TOKENS,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            request["system"] = system

        try:
            message = await self.client.messages.create(**request)

        except anthropic.APIStatusError as error:
            logger.error(
                "Anthropic API error %s: %s",
                error.status_code,
                str(error.body)[:500],
            )
            raise AIServiceError(
                f"Anthropic API returned HTTP {error.status_code}."
            ) from error

        except anthropic.APIConnectionError as error:
            # Включает APITimeoutError.
            raise AIServiceError(
                "Could not connect to Anthropic API."
            ) from error

        text = "".join(
            block.text
            for block in message.content
            if block.type == "text"
        )

        if not text.strip():
            raise AIServiceError(
                "Anthropic API returned a response without text content."
            )

        if message.stop_reason == "max_tokens":
            logger.warning("AI response was truncated (max_tokens reached).")

        return text

    async def aclose(self) -> None:
        await self.client.close()