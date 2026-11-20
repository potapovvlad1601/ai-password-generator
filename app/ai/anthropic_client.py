import httpx

from app.ai.base import BaseAIClient
from app.core.config import settings
from app.core.exceptions import AIServiceError


class AnthropicClient(BaseAIClient):
    API_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self):
        self.api_key = settings.get_anthropic_api_key()
        self.model = settings.anthropic_model
        self.timeout = settings.anthropic_timeout

    async def generate_response(self, prompt: str) -> str:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json",
        }

        payload = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    self.API_URL,
                    headers=headers,
                    json=payload,
                )

                response.raise_for_status()

                data = response.json()

                return "".join(
                    block["text"]
                    for block in data.get("content", [])
                    if block.get("type") == "text"
                )

        except httpx.HTTPStatusError as error:
            raise AIServiceError(
                f"Anthropic API returned HTTP {error.response.status_code}."
            ) from error

        except httpx.RequestError as error:
            raise AIServiceError(
                "Could not connect to Anthropic API."
            ) from error