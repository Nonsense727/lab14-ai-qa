"""Ажил 2, Туршилт 2: зөвхөн КОД (docstring-гүй) өгч бичүүлсэн тестүүд.

AI кодын одоогийн зан төлөвийг oracle болгон ашигласан тул эдгээр
тестүүд кодын алдааг «зөв» гэж баталгаажуулдаг (prompts/ajil2.md).
Энэхүү хавтсан дахь тестүүд pyproject.toml-ын testpaths-д ороогүй тул
үндсэн pytest ажиллуулалтад тоологдохгүй.
"""
from validators import is_valid_email, password_strength


def test_codeonly_no_at_is_false():
    assert is_valid_email("userexample.com") is False


def test_codeonly_multiple_at_is_true_current_behavior():
    # Кодын одоогийн зан төлөв: олон '@' байна гэдэг True
    assert is_valid_email("a@@b.com") is True


def test_codeonly_no_dot_after_at_is_true_current_behavior():
    assert is_valid_email("user@nodot") is True


def test_codeonly_empty_local_is_true_current_behavior():
    assert is_valid_email("@example.com") is True


def test_codeonly_test_domain_is_false():
    assert is_valid_email("user@test.com") is False


def test_codeonly_uppercase_test_domain_is_true_current_behavior():
    # Код тохиолдол мэдрэг тул TEST.COM-ыг дамжуулдаг
    assert is_valid_email("USER@TEST.COM") is True


def test_codeonly_a_at_dot_com_is_true():
    assert is_valid_email("a@.com") is True


def test_codeonly_password_weak_short():
    assert password_strength("abc1") == "weak"


def test_codeonly_password_medium_letters_only():
    assert password_strength("abcdefgh") == "medium"


def test_codeonly_password_strong_letter_and_digit():
    assert password_strength("abcd1234") == "strong"


def test_codeonly_password_medium_digits_only():
    assert password_strength("12345678") == "medium"
