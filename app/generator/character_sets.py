import string

from app.generator.models import PasswordSettings

AMBIGUOUS_CHARACTERS = frozenset("O0l1I")


def get_character_groups(settings: PasswordSettings) -> list[str]:
    """
    Используется и генератором, и анализатором, чтобы оценка
    энтропии всегда соответствовала реальному алфавиту.
    """
    groups: list[str] = []

    if settings.use_lowercase:
        groups.append(string.ascii_lowercase)

    if settings.use_uppercase:
        groups.append(string.ascii_uppercase)

    if settings.use_digits:
        groups.append(string.digits)

    if settings.use_symbols:
        groups.append(string.punctuation)

    if settings.exclude_ambiguous:
        groups = [
            "".join(c for c in group if c not in AMBIGUOUS_CHARACTERS)
            for group in groups
        ]

    return groups


def get_alphabet_size(settings: PasswordSettings) -> int:
    # Группы не пересекаются, поэтому set() не нужен.
    return sum(len(group) for group in get_character_groups(settings))