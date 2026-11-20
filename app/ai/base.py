from abc import ABC, abstractmethod


class BaseAIClient(ABC):

    @abstractmethod
    async def generate_response(self, prompt: str) -> str:
        """
        Sends a prompt to an AI provider
        and returns its response.
        """
        pass