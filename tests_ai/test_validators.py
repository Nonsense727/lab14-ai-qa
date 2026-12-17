"""Ажил 2: validators.py-ийн спецификацид суурилсан тестүүд.

AI-ийн түүхий гаралт (prompts/ajil2.md-ийн Туршилт 1). Тестүүдийг
СПЕЦИФИКАЦИЙН дагуу бичсэн бөгөөд кодын одоогийн үр дүнд тааруулан
засаагүй. Олонлог тохиолдол тодорхойгүй бол (a@.com, A@TEST.COM)
тестийн дотор шийдвэрээ тэмдэглэсэн.
"""
from validators import is_valid_email, password_strength


# ------------------------------------------------------------------ email: valid
def test_valid_email_simple():
    assert is_valid_email("user@example.com") is True


def test_valid_email_minimal_domain():
    # docstring-ийн жишээ: b.co
    assert is_valid_email("a@b.co") is True


def test_valid_email_with_dots_and_subdomain():
    assert is_valid_email("first.last@sub.example.com") is True


# ------------------------------------------------------------------ email: invalid
def test_email_without_at_rejected():
    assert is_valid_email("userexample.com") is False


def test_email_multiple_at_rejected():
    # Spec rule 1: '@' яг НЭГ байх ёстой
    assert is_valid_email("a@@b.com") is False


def test_email_second_at_in_domain_rejected():
    # Spec rule 1: '@' яг НЭГ байх ёстой
    assert is_valid_email("a@b@c.com") is False


def test_email_no_dot_after_at_rejected():
    # Spec rule 2: '@'-ийн дараа дор хаяж нэг '.' байх ёстой
    assert is_valid_email("user@nodot") is False


def test_email_dot_only_before_at_rejected():
    # Spec rule 2: '.' нь '@'-ийн ДАРАА байх ёстой (өмнөх цэг тоолохгүй)
    assert is_valid_email("user.name@nodot") is False


def test_email_empty_local_part_rejected():
    # Spec rule 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
    assert is_valid_email("@example.com") is False


def test_email_empty_string_rejected():
    assert is_valid_email("") is False


def test_email_test_domain_rejected():
    # Spec rule 4: test.com домэйныг хүлээж авахгүй
    assert is_valid_email("user@test.com") is False


def test_email_uppercase_test_domain_rejected():
    # Спецификаци тодорхойгүй тохиолдол (A@TEST.COM): домэйн нь
    # тохиолдол үл тоомсорлодог (case-insensitive) гэж шийдсэн —
    # TEST.COM бол test.com домэйн мөн тул хүлээж авахгүй.
    assert is_valid_email("USER@TEST.COM") is False


def test_email_at_dot_com_literal_spec():
    # Спецификаци тодорхойгүй тохиолдол (a@.com): spec-ийн 4 дүрмийг
    # үгчилэн мөрдвөл ('.' байгаа, '@' нэг, local хоосон биш) True болно.
    # Домен шошго хоосон байхыг хориглосон дүрэм spec-д байхгүй тул
    # үгчилсэн тайлбарыг сонгосон.
    assert is_valid_email("a@.com") is True


# ------------------------------------------------------------------ password
def test_password_weak_short_with_digit_and_letter():
    assert password_strength("abc123") == "weak"  # урт 6 < 8


def test_password_weak_exactly_seven_chars():
    assert password_strength("1234567") == "weak"  # boundary: 7 < 8


def test_password_medium_letters_only_eight_chars():
    assert password_strength("abcdefgh") == "medium"  # тоо дутуу


def test_password_medium_digits_only_eight_chars():
    assert password_strength("12345678") == "medium"  # үсэг дутуу


def test_password_medium_symbols_only_eight_chars():
    assert password_strength("!!!!!!!!") == "medium"  # тоо ч үсэг ч байхгүй


def test_password_strong_exactly_eight_chars_letter_and_digit():
    assert password_strength("abcd1234") == "strong"  # boundary: яг 8


def test_password_strong_longer_password():
    assert password_strength("Password123") == "strong"


def test_password_weak_empty():
    assert password_strength("") == "weak"
