from math import log2
from types import ModuleType
from unittest.mock import patch

import pytest

from app.generator.character_sets import get_character_groups
from app.generator.models import PasswordSettings
from app.generator.password_analyzer import PasswordAnalyzer, ZxcvbnPasswordAnalyzer
from app.generator.password_generator import PasswordGenerator


@pytest.fixture
def analyzer() -> PasswordAnalyzer:
    return PasswordAnalyzer()


def make_settings(length: int = 20, **flags: bool) -> PasswordSettings:
    return PasswordSettings(length=length, **flags)


ONLY_LOWER = {"use_uppercase": False, "use_digits": False, "use_symbols": False}
ONLY_UPPER = {"use_lowercase": False, "use_digits": False, "use_symbols": False}
ONLY_DIGITS = {"use_lowercase": False, "use_uppercase": False, "use_symbols": False}
ONLY_SYMBOLS = {"use_lowercase": False, "use_uppercase": False, "use_digits": False}


# ---------- Ввод ----------

def test_empty_password_raises(analyzer):
    with pytest.raises(ValueError):
        analyzer.analyze("")


# ---------- Определение типов символов ----------

@pytest.mark.parametrize(
    "password, lower, upper, digits, symbols",
    [
        ("abc", True, False, False, False),
        ("ABC", False, True, False, False),
        ("123", False, False, True, False),
        ("!@#", False, False, False, True),
        ("aB3!", True, True, True, True),
        ("abc123", True, False, True, False),
        ("Ab!", True, True, False, True),
    ],
)
def test_character_flags(analyzer, password, lower, upper, digits, symbols):
    result = analyzer.analyze(password)

    assert result.has_lowercase is lower
    assert result.has_uppercase is upper
    assert result.has_digits is digits
    assert result.has_symbols is symbols


def test_length_is_actual_password_length(analyzer):
    assert analyzer.analyze("aB3!xY9?").length == 8


# ---------- Размер алфавита ----------

@pytest.mark.parametrize(
    "flags, expected",
    [
        ({}, 94),                          # 26 + 26 + 10 + 32
        (ONLY_LOWER, 26),
        (ONLY_UPPER, 26),
        (ONLY_DIGITS, 10),
        (ONLY_SYMBOLS, 32),
        ({"use_symbols": False}, 62),
        ({"exclude_ambiguous": True}, 89),  # 25 + 24 + 8 + 32
        ({**ONLY_DIGITS, "exclude_ambiguous": True}, 8),
    ],
)
def test_alphabet_size(analyzer, flags, expected):
    settings = make_settings(**flags)

    assert analyzer.analyze("x" * 20, settings).alphabet_size == expected


def test_alphabet_groups_do_not_overlap():
    # alphabet_size считается как сумма длин групп;
    # это верно только если группы не пересекаются.
    for flags in ({}, {"exclude_ambiguous": True}):
        pool = "".join(get_character_groups(make_settings(**flags)))
        assert len(pool) == len(set(pool))


def test_alphabet_size_matches_generator_pool(analyzer):
    # Защита от расхождения анализатора и генератора.
    for flags in ({}, {"exclude_ambiguous": True}, ONLY_DIGITS):
        settings = make_settings(**flags)
        password = PasswordGenerator(settings).generate()
        pool = set("".join(get_character_groups(settings)))

        assert analyzer.analyze(password, settings).alphabet_size == len(pool)


# ---------- Энтропия ----------

def test_entropy_formula(analyzer):
    settings = make_settings(length=20)
    result = analyzer.analyze("x" * 20, settings)

    assert result.entropy_bits == pytest.approx(20 * log2(94))
    assert result.entropy_bits == pytest.approx(131.1, abs=0.1)


def test_entropy_with_ambiguous_excluded(analyzer):
    settings = make_settings(length=20, exclude_ambiguous=True)
    result = analyzer.analyze("x" * 20, settings)

    assert result.entropy_bits == pytest.approx(20 * log2(89))
    assert result.entropy_bits == pytest.approx(129.5, abs=0.1)


def test_entropy_uses_actual_password_length(analyzer):
    settings = make_settings(length=20)

    short = analyzer.analyze("x" * 10, settings)
    long = analyzer.analyze("x" * 20, settings)

    assert long.entropy_bits == pytest.approx(2 * short.entropy_bits)


def test_without_settings_entropy_is_unknown(analyzer):
    result = analyzer.analyze("aB3!xY9?")

    assert result.alphabet_size == 0
    assert result.entropy_bits is None
    assert result.strength == "Unknown"


# ---------- Категории надёжности ----------

@pytest.mark.parametrize(
    "entropy, expected",
    [
        (None, "Unknown"),
        (0, "Very weak"),
        (39.99, "Very weak"),
        (40, "Weak"),
        (59.99, "Weak"),
        (60, "Moderate"),
        (79.99, "Moderate"),
        (80, "Strong"),
        (99.99, "Strong"),
        (100, "Very strong"),
        (131.1, "Very strong"),
    ],
)
def test_strength_thresholds(entropy, expected):
    assert PasswordAnalyzer._get_strength(entropy) == expected


@pytest.mark.parametrize(
    "length, flags, expected",
    [
        (4, ONLY_DIGITS, "Very weak"),   # 4 * log2(10)  = 13.3 бит
        (8, ONLY_LOWER, "Very weak"),    # 8 * log2(26)  = 37.6 бит
        (10, ONLY_LOWER, "Weak"),        # 10 * log2(26) = 47.0 бит
        (12, {}, "Moderate"),            # 12 * log2(94) = 78.7 бит
        (13, {}, "Strong"),              # 13 * log2(94) = 85.2 бит
        (20, {}, "Very strong"),         # 20 * log2(94) = 131.1 бит
    ],
)
def test_strength_end_to_end(analyzer, length, flags, expected):
    settings = make_settings(length=length, **flags)

    assert analyzer.analyze("x" * length, settings).strength == expected


def test_zxcvbn_analyzer_uses_estimated_guesses_for_manual_password():
    fake_zxcvbn_module = ModuleType("zxcvbn")
    fake_zxcvbn_module.zxcvbn = lambda password: {
        "score": 1,
        "guesses_log10": 4.0,
    }

    with patch.dict("sys.modules", {"zxcvbn": fake_zxcvbn_module}):
        result = ZxcvbnPasswordAnalyzer().analyze("password1")

    assert result.length == 9
    assert result.has_lowercase is True
    assert result.has_digits is True
    assert result.alphabet_size == 0
    assert result.entropy_bits == pytest.approx(4 * log2(10))
    assert result.strength == "Weak"
