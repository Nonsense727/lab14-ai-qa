#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


PLACEHOLDERS = {"-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"}
REQUIRED_FIELDS = [
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
]
OPTIONAL_FIELDS = ["ext_phone", "room"]
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION_VALUES = {"Бакалавр", "Магистр", "Доктор"}


def is_missing(value):
    """Толийн 'утгагүй (орлуулагч) утга': хоосон, зөвхөн зай, -, 0,
    'мэдээлэл байхгүй' (буруу бичигдсэн '...байхгvй' хувилбартай)."""
    if value is None:
        return True
    stripped = str(value).strip()
    if stripped == "":
        return True
    return stripped.lower() in PLACEHOLDERS


def parse_date(value):
    """'YYYY-MM-DD' хэлбэрийн огноог date болгоно; болохгүй бол None."""
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: яг ижил мөр (доод хуулбар нь зөрчил).
    U2: нэг staff_id өөр овог/нэртэй хүнд давхар олгогдсон (доод мөр)."""
    found = []
    seen = set()
    first_person_by_id = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        staff_id = r.get("staff_id")
        if staff_id and not is_missing(staff_id):
            person = (r.get("lastname"), r.get("firstname"))
            if staff_id in first_person_by_id:
                if first_person_by_id[staff_id] != person:
                    found.append((n, "U2 staff_id өөр хүнд давхар олгогдсон"))
            else:
                first_person_by_id[staff_id] = person
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбарт утгагүй (хоосон/орлуулагч) утга байгаа эсэх.
    Сонголтот талбарт (ext_phone, room) яг хоосон утга нь зөрчил биш
    боловч орлуулагч тэмдэгт ('0', '-', 'мэдээлэл байхгүй' ...) нь
    хуурамч утга тул C1-ээр тоолно."""
    found = []
    for n, r in rows:
        for field in REQUIRED_FIELDS:
            if is_missing(r.get(field)):
                found.append((n, f"C1 {field} дутуу/орлуулагч утга"))
        for field in OPTIONAL_FIELDS:
            value = r.get(field)
            if value is not None and str(value) != "" and is_missing(value):
                found.append((n, f"C1 {field} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
STAFF_ID_RE = re.compile(r"^S\d{5}$")
EXT_PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яё]?$")


def check_validity(rows):
    """Формат шалгалтыг утга байгаа үед л хийнэ (толийн тохиролцоо).
    V1 staff_id, V2 email, V3 ext_phone, V4 room,
    V5 hire_date буруу хэлбэр/огноо, V6 hire_date as-of-ын дараа,
    V7 updated_at буруу хэлбэр/огноо."""
    found = []
    for n, r in rows:
        v = r.get("staff_id")
        if not is_missing(v) and not STAFF_ID_RE.match(str(v)):
            found.append((n, "V1 staff_id буруу формат (S+5 орон)"))
        v = r.get("email")
        if not is_missing(v):
            email = str(v)
            if email.count("@") != 1 or not EMAIL_RE.match(email):
                found.append((n, "V2 email буруу формат/олон хаяг"))
        v = r.get("ext_phone")
        if not is_missing(v) and not EXT_PHONE_RE.match(str(v)):
            found.append((n, "V3 ext_phone яг 4 орон биш"))
        v = r.get("room")
        if not is_missing(v) and not ROOM_RE.match(str(v)):
            found.append((n, "V4 room буруу формат (3 орон + кирилл жижиг үсэг)"))
        v = r.get("hire_date")
        if not is_missing(v):
            parsed = parse_date(v)
            if parsed is None:
                found.append((n, "V5 hire_date буруу хэлбэр/огноо"))
            elif parsed > AS_OF:
                found.append((n, "V6 hire_date as-of огнооны дараа"))
        v = r.get("updated_at")
        if not is_missing(v) and parse_date(v) is None:
            found.append((n, "V7 updated_at буруу хэлбэр/огноо"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1: нэрэнд кириллээс бусад тэмдэгт (латин үсэг орно).
    K2: нэрэнд эх/төгсгөл/дотор илүү зай.
    K3: job_title хяналттай жагсаалтын гадуур.
    K4: education яг Бакалавр/Магистр/Доктор биш.
    (Бичиг үсэг, ангилал, зайн тогтвортой байдал — толийн
    'Consistency' асуулт.)"""
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            v = r.get(field)
            if is_missing(v):
                continue
            text = str(v)
            if re.search(r"[^\u0400-\u04FF\-\s]", text):
                found.append((n, f"K1 {field}-нд кирилл бус тэмдэгт (латин?)"))
            if text != text.strip() or "  " in text:
                found.append((n, f"K2 {field}-нд илүү зай"))
        v = r.get("job_title")
        if not is_missing(v) and str(v) not in JOB_TITLES:
            found.append((n, "K3 job_title жагсаалтын гадуур"))
        v = r.get("education")
        if not is_missing(v) and str(v) not in EDUCATION_VALUES:
            found.append((n, "K4 education зөвшөөрөгдсөн утга биш"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id лавлахт байхгүй. A2: unit_name лавлахтай яг таарахгүй."""
    found = []
    for n, r in rows:
        unit_id = r.get("unit_id")
        if is_missing(unit_id):
            continue
        if unit_id not in units:
            found.append((n, "A1 unit_id лавлахт байхгүй"))
        elif not is_missing(r.get("unit_name")) and r.get("unit_name") != units[unit_id]:
            found.append((n, "A2 unit_name лавлахтай таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй)."""
    found = []
    for n, r in rows:
        v = r.get("updated_at")
        if is_missing(v):
            continue
        parsed = parse_date(v)
        if parsed is not None and parsed < date(2024, 9, 1):
            found.append((n, "T1 updated_at 2 жилээс илүү хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r.get(f) for f in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r.get(f) for f in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
