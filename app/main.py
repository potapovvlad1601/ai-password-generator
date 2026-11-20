import asyncio

from app.ai.ai_assistant import AIAssistant
from app.ai.base import BaseAIClient
from app.generator.models import PasswordSettings
from app.services.password_service import PasswordService


class MockAIClient(BaseAIClient):
    async def generate_response(self, prompt: str) -> str:
        print("Prompt successfully generated:")
        print(prompt)

        return "This is a test response from the AI client."


async def main():
    settings = PasswordSettings(
        length=20,
        use_lowercase=True,
        use_uppercase=True,
        use_digits=True,
        use_symbols=True,
    )

    password_service = PasswordService()
    result = password_service.generate_password(settings)

    print("Generated password length:", len(result.password))

    client = MockAIClient()
    assistant = AIAssistant(client)

    response = await assistant.get_security_advice(
        settings=settings,
        analysis=result.analysis,
    )

    print("\nAI response:")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())