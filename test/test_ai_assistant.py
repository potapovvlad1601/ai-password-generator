import asyncio
from unittest.mock import AsyncMock

from app.ai.ai_assistant import AIAssistant, SYSTEM_PROMPT
from app.generator.models import PasswordSettings
from app.generator.password_analyzer import PasswordAnalysis


def make_analysis(entropy_bits: float | None = 104.9) -> PasswordAnalysis:
    return PasswordAnalysis(
        length=16,
        has_lowercase=True,
        has_uppercase=True,
        has_digits=True,
        has_symbols=True,
        alphabet_size=94,
        entropy_bits=entropy_bits,
        strength="Very strong",
    )


def test_build_user_prompt_contains_configuration_and_analysis():
    settings = PasswordSettings(length=16, exclude_ambiguous=True)

    prompt = AIAssistant._build_user_prompt(settings, make_analysis())

    assert "Length: 16" in prompt
    assert "Lowercase enabled: True" in prompt
    assert "Uppercase enabled: True" in prompt
    assert "Digits enabled: True" in prompt
    assert "Special characters enabled: True" in prompt
    assert "Ambiguous characters excluded: True" in prompt
    assert "Alphabet size: 94" in prompt
    assert "Estimated entropy: 104.9 bits" in prompt
    assert "Strength category: Very strong" in prompt


def test_build_user_prompt_marks_missing_entropy_as_unknown():
    prompt = AIAssistant._build_user_prompt(
        PasswordSettings(length=12), make_analysis(entropy_bits=None)
    )

    assert "Estimated entropy: unknown" in prompt


def test_get_security_advice_sends_prompt_and_system_prompt_to_client():
    client = AsyncMock()
    client.generate_response.return_value = "Используйте более длинный пароль."
    assistant = AIAssistant(client)
    settings = PasswordSettings(length=16)
    analysis = make_analysis()

    response = asyncio.run(assistant.get_security_advice(settings, analysis))

    assert response == "Используйте более длинный пароль."
    client.generate_response.assert_awaited_once_with(
        AIAssistant._build_user_prompt(settings, analysis),
        system=SYSTEM_PROMPT,
    )
