from abc import ABC, abstractmethod


class BaseAIClient(ABC):

    @abstractmethod
    async def generate_response(self, prompt: str, system: str | None = None) -> str:
        """
        Sends a prompt (and an optional system prompt) to an AI provider
        and returns its response.
        """
        pass