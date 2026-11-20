from dataclasses import dataclass
from math import log2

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

    def analyze(
        self,
        password: str,
        settings: PasswordSettings | None = None,
    ) -> PasswordAnalysis:
        if not password:
            raise ValueError("Password cannot be empty.")

        has_lowercase = any(char.islower() for char in password)
        has_uppercase = any(char.isupper() for char in password)
        has_digits = any(char.isdigit() for char in password)
        has_symbols = any(not char.isalnum() for char in password)

        entropy_bits = None
        alphabet_size = 0

        if settings is not None:
            alphabet_size = self._get_alphabet_size(settings)

            if alphabet_size > 0:
                entropy_bits = len(password) * log2(alphabet_size)

        strength = self._get_strength(entropy_bits)

        return PasswordAnalysis(
            length=len(password),
            has_lowercase=has_lowercase,
            has_uppercase=has_uppercase,
            has_digits=has_digits,
            has_symbols=has_symbols,
            alphabet_size=alphabet_size,
            entropy_bits=entropy_bits,
            strength=strength,
        )


    @staticmethod
    def _get_alphabet_size(settings: PasswordSettings) -> int:
        import string

        groups = []

        if settings.use_lowercase:
            groups.append(string.ascii_lowercase)

        if settings.use_uppercase:
            groups.append(string.ascii_uppercase)

        if settings.use_digits:
            groups.append(string.digits)

        if settings.use_symbols:
            groups.append(string.punctuation)

        if settings.exclude_ambiguous:
            ambiguous_characters = "O0l1I"

            groups = [
                "".join(
                    char for char in group
                    if char not in ambiguous_characters
                )
                for group in groups
            ]

        return len(set("".join(groups)))


    @staticmethod
    def _get_strength(entropy_bits: float | None) -> str:
        if entropy_bits is None:
            return "Unknown"

        if entropy_bits < 40:
            return "Very weak"
        elif entropy_bits < 60:
            return "Weak"
        elif entropy_bits < 80:
            return "Moderate"
        elif entropy_bits < 100:
            return "Strong"
        else:
            return "Very strong"