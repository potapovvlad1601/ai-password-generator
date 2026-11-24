import string

import pytest
from pydantic import ValidationError

from app.generator.character_sets import AMBIGUOUS_CHARACTERS
from app.generator.models import PasswordSettings
from app.generator.password_generator import PasswordGenerator

# Флаг настройки -> набор символов группы
GROUPS = {
    "use_lowercase": string.ascii_lowercase,
    "use_uppercase": string.ascii_uppercase,
    "use_digits": string.digits,
    "use_symbols": string.punctuation,
}

ITERATIONS = 200


def make_settings(length: int = 20, **flags: bool) -> PasswordSettings:
    """Все группы включены, кроме тех, что отключены через flags."""
    return PasswordSettings(length=length, **flags)


def generate(settings: PasswordSettings) -> str:
    return PasswordGenerator(settings).generate()


def enabled_groups(settings: PasswordSettings) -> list[str]:
    return [chars for flag, chars in GROUPS.items() if getattr(settings, flag)]


# ---------- Длина ----------

@pytest.mark.parametrize("length", [4, 5, 16, 20, 64, 128])
def test_length_matches_settings(length):
    assert len(generate(make_settings(length=length))) == length


@pytest.mark.parametrize("length", [4, 128])
def test_boundary_lengths_are_valid(length):
    settings = make_settings(length=length)

    assert len(generate(settings)) == length


# ---------- Состав ----------

def test_contains_every_enabled_group():
    settings = make_settings(length=20)
    groups = enabled_groups(settings)

    for _ in range(ITERATIONS):
        password = generate(settings)
        for group in groups:
            assert any(c in group for c in password), (
                f"Нет символа из группы {group!r}"
            )


def test_minimum_length_has_exactly_one_char_per_group():
    # length == числу групп: в пароле ровно по одному символу из каждой
    settings = make_settings(length=4)
    groups = enabled_groups(settings)

    for _ in range(ITERATIONS):
        password = generate(settings)
        for group in groups:
            assert sum(c in group for c in password) == 1


@pytest.mark.parametrize(
    "flags",
    [
        {"use_symbols": False},
        {"use_digits": False, "use_symbols": False},
        {"use_lowercase": False, "use_uppercase": False, "use_symbols": False},
        {"use_lowercase": False, "use_uppercase": False, "use_digits": False},
    ],
)
def test_disabled_groups_never_appear(flags):
    settings = make_settings(length=30, **flags)
    allowed = set("".join(enabled_groups(settings)))

    for _ in range(ITERATIONS):
        assert set(generate(settings)) <= allowed


@pytest.mark.parametrize("flag", list(GROUPS))
def test_single_group_only(flag):
    flags = {f: f == flag for f in GROUPS}
    settings = PasswordSettings(length=15, **flags)

    for _ in range(ITERATIONS):
        assert set(generate(settings)) <= set(GROUPS[flag])


# ---------- Неоднозначные символы ----------

def test_ambiguous_characters_excluded():
    settings = make_settings(length=40, exclude_ambiguous=True)

    for _ in range(ITERATIONS):
        assert not (set(generate(settings)) & AMBIGUOUS_CHARACTERS)


def test_ambiguous_characters_can_appear_when_not_excluded():
    # Вероятность ни разу не встретить хотя бы один из 5 символов
    # за 200 * 40 выборок пренебрежимо мала.
    settings = make_settings(length=40, exclude_ambiguous=False)
    seen = set()

    for _ in range(ITERATIONS):
        seen |= set(generate(settings)) & AMBIGUOUS_CHARACTERS

    assert seen == AMBIGUOUS_CHARACTERS


def test_every_group_present_with_ambiguous_excluded():
    settings = make_settings(length=4, exclude_ambiguous=True)
    groups = [
        "".join(c for c in g if c not in AMBIGUOUS_CHARACTERS)
        for g in enabled_groups(settings)
    ]

    for _ in range(ITERATIONS):
        password = generate(settings)
        for group in groups:
            assert any(c in group for c in password)


# ---------- Случайность ----------

def test_passwords_are_different():
    settings = make_settings(length=20)
    passwords = {generate(settings) for _ in range(ITERATIONS)}

    # Коллизия при 131 бите энтропии невозможна на практике
    assert len(passwords) == ITERATIONS


def test_shuffle_moves_guaranteed_characters():
    # Если бы shuffle не работал, первым всегда стоял бы
    # строчный символ (первая включённая группа).
    settings = make_settings(length=20)
    first_chars = {generate(settings)[0] for _ in range(ITERATIONS)}

    assert any(c not in string.ascii_lowercase for c in first_chars)


# ---------- Валидация настроек ----------

def test_no_groups_enabled_raises():
    with pytest.raises(ValidationError):
        PasswordSettings(
            length=16,
            use_lowercase=False,
            use_uppercase=False,
            use_digits=False,
            use_symbols=False,
        )


def test_length_smaller_than_enabled_groups_raises():
    with pytest.raises(ValidationError):
        PasswordSettings(
            length=3,
            use_lowercase=True,
            use_uppercase=True,
            use_digits=True,
            use_symbols=True,
        )


@pytest.mark.parametrize("length", [0, 3, 129, 1000])
def test_length_out_of_range_raises(length):
    with pytest.raises(ValidationError):
        PasswordSettings(length=length)