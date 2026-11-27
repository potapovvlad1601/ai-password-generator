from unittest.mock import Mock, patch

from app.generator.models import PasswordSettings
from app.generator.password_analyzer import PasswordAnalysis
from app.services.password_service import PasswordService


def make_analysis() -> PasswordAnalysis:
    return PasswordAnalysis(
        length=16,
        has_lowercase=True,
        has_uppercase=True,
        has_digits=True,
        has_symbols=True,
        alphabet_size=94,
        entropy_bits=104.9,
        strength="Very strong",
    )


def test_generate_password_returns_generated_password_and_analysis():
    settings = PasswordSettings(length=16)
    analysis = make_analysis()

    with patch("app.services.password_service.PasswordGenerator") as generator_class:
        generator_class.return_value.generate.return_value = "aB3!password1234"
        service = PasswordService()
        service.generated_password_analyzer = Mock()
        service.generated_password_analyzer.analyze.return_value = analysis

        result = service.generate_password(settings)

    assert result.password == "aB3!password1234"
    assert result.analysis is analysis
    generator_class.assert_called_once_with(settings)
    service.generated_password_analyzer.analyze.assert_called_once_with(
        password="aB3!password1234", settings=settings
    )


def test_analyze_password_uses_zxcvbn_analyzer_for_user_input():
    service = PasswordService()
    service.user_password_analyzer = Mock()
    analysis = make_analysis()
    service.user_password_analyzer.analyze.return_value = analysis

    result = service.analyze_password("aB3!password1234")

    assert result is analysis
    service.user_password_analyzer.analyze.assert_called_once_with(
        "aB3!password1234"
    )
