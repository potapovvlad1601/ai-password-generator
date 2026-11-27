from dataclasses import dataclass
from math import log2

from app.generator.character_sets import get_alphabet_size
from app.generator.models import PasswordSettings


@dataclass
class PasswordAnalysis:
    length: int
    has_lowercase: bool
    has_uppercase: bool
    has_digits: bool
    has_symbols: bool
    alphabet_size: int
    entropy_bits: float | None
    strength: str


class PasswordAnalyzer:
    def analyze(self, password: str, settings: PasswordSettings | None = None) -> PasswordAnalysis:
        if not password:
            raise ValueError("Password cannot be empty.")

        entropy_bits = None
        alphabet_size = 0

        if settings is not None:
            alphabet_size = get_alphabet_size(settings)

            if alphabet_size > 0:
                # Верхняя граница: не учитывает требование
                # "минимум один символ из каждой группы".
                entropy_bits = len(password) * log2(alphabet_size)

        return PasswordAnalysis(
            length=len(password),
            has_lowercase=any(c.islower() for c in password),
            has_uppercase=any(c.isupper() for c in password),
            has_digits=any(c.isdigit() for c in password),
            has_symbols=any(not c.isalnum() for c in password),
            alphabet_size=alphabet_size,
            entropy_bits=entropy_bits,
            strength=self._get_strength(entropy_bits),
        )

    @staticmethod
    def _get_strength(entropy_bits: float | None) -> str:
        if entropy_bits is None:
            return "Unknown"
        if entropy_bits < 40:
            return "Very weak"
        if entropy_bits < 60:
            return "Weak"
        if entropy_bits < 80:
            return "Moderate"
        if entropy_bits < 100:
            return "Strong"
        return "Very strong"


class ZxcvbnPasswordAnalyzer:
    """Оценивает пароль, введённый пользователем, с помощью zxcvbn."""

    _STRENGTH_BY_SCORE = (
        "Very weak",
        "Weak",
        "Moderate",
        "Strong",
        "Very strong",
    )

    def analyze(self, password: str) -> PasswordAnalysis:
        if not password:
            raise ValueError("Password cannot be empty.")

        # Импорт отложен: словари zxcvbn нужны только при ручном анализе.
        from zxcvbn import zxcvbn

        result = zxcvbn(password)
        score = result["score"]

        return PasswordAnalysis(
            length=len(password),
            has_lowercase=any(c.islower() for c in password),
            has_uppercase=any(c.isupper() for c in password),
            has_digits=any(c.isdigit() for c in password),
            has_symbols=any(not c.isalnum() for c in password),
            alphabet_size=0,
            entropy_bits=result["guesses_log10"] * log2(10),
            strength=self._STRENGTH_BY_SCORE[score],
        )
