#!/usr/bin/env python3
"""Ажил 4: хэрэглэгчийн өгөгдлийн чанарыг шалгах скрипт (өөрийн бичсэн).

Ажиллуулах:  python3 check_data.py [файл]   (өгөөгүй бол users.csv)

Шалгах зүйлс:
  - мөрийн тоо
  - хоосон талбар
  - и-мэйлийн формат (локал@домэйн.tld)
  - насны муж: 0 < age < 120
  - и-мэйлийн давхардал

Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-ын конвенц).
"""
import csv
import re
import sys
from collections import defaultdict

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FIELDS = ["name", "email", "age", "country", "role"]


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"Нийт мөр: {len(rows)}")

    seen_emails = defaultdict(list)
    for i, r in enumerate(rows, start=2):
        for field in FIELDS:
            if r.get(field) is None or str(r[field]).strip() == "":
                problems.append(f"Мөр {i}: {field} хоосон байна")
        email = (r.get("email") or "").strip()
        if email:
            seen_emails[email.lower()].append(i)
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {i}: email '{email}' буруу форматтай")
        age_raw = (r.get("age") or "").strip()
        if age_raw:
            try:
                age = int(age_raw)
            except ValueError:
                problems.append(f"Мөр {i}: age '{age_raw}' тоо биш байна")
            else:
                if not (0 < age < 120):
                    problems.append(
                        f"Мөр {i}: age={age} — мужаас гадуур (0<age<120 шаардлагатай)"
                    )

    for email, line_numbers in seen_emails.items():
        if len(line_numbers) > 1:
            joined = ", ".join(str(n) for n in line_numbers)
            problems.append(f"Мөр {joined}: email '{email}' давхардсан")

    for p in problems:
        print(p)
    if not problems:
        print("Асуудал олдсонгүй")
    print(f"Нийт асуудал: {len(problems)}")
    return problems


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "users.csv"
    found = check(target)
    sys.exit(1 if found else 0)
