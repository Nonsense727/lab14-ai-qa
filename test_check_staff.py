"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# ------------------------------------------------------------------ U2
def test_u2_same_staff_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Цолмон", firstname="Сүх"))
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u2_same_staff_id_same_person_is_not_flagged():
    rows = rows_of(row(), row(email="other.b@example.edu"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_required_email_empty_is_found():
    assert [n for n, _ in check_completeness(rows_of(row(email="")))] == [2]


def test_c1_placeholder_room_misspelled_is_found():
    # 'мэдээлэл байхгvй' — кирилл ү-гийн оронд латин v бичигдсэн орлуулагч
    assert [n for n, _ in check_completeness(rows_of(row(room="мэдээлэл байхгvй")))] == [2]


def test_c1_ext_phone_zero_placeholder_is_found():
    assert [n for n, _ in check_completeness(rows_of(row(ext_phone="0")))] == [2]


def test_c1_clean_row_has_no_violation():
    assert check_completeness(rows_of(row())) == []


def test_c1_optional_fields_truly_empty_are_not_violations():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
def test_v2_multiple_emails_in_one_cell_is_found():
    rows = rows_of(row(email="a@example.edu; b@example.edu"))
    assert [n for n, _ in check_validity(rows)] == [2]


def test_v4_room_with_latin_suffix_is_found():
    assert [n for n, _ in check_validity(rows_of(row(room="304a")))] == [2]


def test_v6_hire_date_after_as_of_is_found():
    assert [n for n, _ in check_validity(rows_of(row(hire_date="2027-01-01")))] == [2]


def test_v_hire_date_exactly_on_as_of_is_clean():
    # Зааг утга: 2026-09-01 нь as-of-той тэнцүү тул 'дараа' биш
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_v_clean_row_with_cyrillic_room_suffix_has_no_violation():
    assert check_validity(rows_of(row(room="304а"))) == []


# ------------------------------------------------------------------ Consistency
def test_k1_latin_letter_in_firstname_is_found():
    # Эхний үсэг нь латин T (кирилл Т биш)
    assert [n for n, _ in check_consistency(rows_of(row(firstname="Tэмүүлэн")))] == [2]


def test_k2_trailing_space_in_lastname_is_found():
    assert [n for n, _ in check_consistency(rows_of(row(lastname="Бат ")))] == [2]


def test_k4_education_outside_list_is_found():
    assert [n for n, _ in check_consistency(rows_of(row(education="Master")))] == [2]


def test_k_clean_hyphenated_name_has_no_violation():
    # Зураас (-) зөвшөөрөгдсөн тул false positive гаргахгүй
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ"))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_id_is_found():
    rows = rows_of(row(unit_id="U99"))
    assert [n for n, _ in check_accuracy(rows, UNITS)] == [2]


def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_name="Хүний нөөцийн алба"))
    assert [n for n, _ in check_accuracy(rows, UNITS)] == [2]


def test_a_clean_row_matching_directory_has_no_violation():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_updated_before_cutoff_is_found():
    # Зааг утгаас нэг өдрийн өмнө: 2024-08-31 < 2024-09-01
    assert [n for n, _ in check_timeliness(rows_of(row(updated_at="2024-08-31")))] == [2]


def test_t_updated_exactly_on_cutoff_is_clean():
    # Зааг утга: 2024-09-01 нь '< 2024-09-01' биш тул хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t_invalid_date_is_not_flagged_by_timeliness():
    # Буруу хэлбэрийн огноог Validity (V7) хариуцна, Timeliness биш
    assert check_timeliness(rows_of(row(updated_at="bogus"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k1_anonymity_singleton_row_is_found():
    rows = rows_of(
        row(),
        row(staff_id="S10002", email="sukh.b@example.edu"),
        row(staff_id="S10003", email="temuulen.b@example.edu", education="Доктор"),
    )
    assert k_anonymity(rows) == [4]


def test_k1_anonymity_shared_combination_has_no_singleton():
    rows = rows_of(
        row(),
        row(staff_id="S10002", email="sukh.b@example.edu"),
    )
    assert k_anonymity(rows) == []
