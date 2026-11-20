from app.ai.base import BaseAIClient
from app.generator.models import PasswordSettings
from app.generator.password_analyzer import PasswordAnalysis


class AIAssistant:
    def __init__(self, client: BaseAIClient):
        self.client = client

    async def get_security_advice(
        self,
        settings: PasswordSettings,
        analysis: PasswordAnalysis,
    ) -> str:
        prompt = self._build_security_prompt(
            settings=settings,
            analysis=analysis,
        )

        return await self.client.generate_response(prompt)

    @staticmethod
    def _build_security_prompt(
        settings: PasswordSettings,
        analysis: PasswordAnalysis,
    ) -> str:
        return f"""
You are a cybersecurity assistant specializing in password security.

Analyze the following password generation configuration and its
calculated characteristics.

Generation settings:
- Length: {settings.length}
- Lowercase letters enabled: {settings.use_lowercase}
- Uppercase letters enabled: {settings.use_uppercase}
- Digits enabled: {settings.use_digits}
- Special characters enabled: {settings.use_symbols}
- Ambiguous characters excluded: {settings.exclude_ambiguous}

Analysis:
- Actual length: {analysis.length}
- Contains lowercase letters: {analysis.has_lowercase}
- Contains uppercase letters: {analysis.has_uppercase}
- Contains digits: {analysis.has_digits}
- Contains special characters: {analysis.has_symbols}
- Alphabet size: {analysis.alphabet_size}
- Estimated entropy: {analysis.entropy_bits}
- Estimated strength category: {analysis.strength}

Your tasks:
1. Explain the security characteristics of this configuration.
2. Explain what the estimated entropy means.
3. Identify potential weaknesses or limitations.
4. Give practical recommendations for improving password security.

Important rules:
- Never ask the user to provide their actual password.
- Do not invent security guarantees.
- Explain that entropy is an estimate based on generation assumptions.
- Keep the answer understandable for a beginner.
- Do not claim that a password is absolutely unbreakable.
"""