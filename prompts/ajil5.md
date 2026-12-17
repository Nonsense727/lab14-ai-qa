# Ажил 5б — Prompt болон AI-ийн түүхий гаралт

- **AI туслах (AI 2):** DeepSeek V4.1 Flash Free (OpenCode CLI,
  `opencode/deepseek-v4.1-flash-free`)
- **Огноо:** 2026-12-17
- **Тэмдэглэл:** Ажил 1–4-т Muse Ember 1.1 Free ашигласан; 5б-д
  лабораториын «AI туслахууд (2+)» шаардлагын дагуу хоёр дахь туслахыг
  ашигласан. Өгөгдөл бүрэн зохиомол тул `DATA_DICTIONARY.md` болон
  `staff.csv`-ийн эхний 10 өгөгдлийн мөрийг (толгойтой) өгөх нь
  журамд нийцнэ.

## Оюутны prompt

`opencode run -m opencode/deepseek-v4.1-flash-free --file DATA_DICTIONARY.md`
командаар хавсаргаж дараах мессеж илгээв:

> Attached is DATA_DICTIONARY.md (data specification, Mongolian).
> Below are the first 10 data rows of staff.csv (all values fictional).
> List the data-quality check rules you would write for this dataset,
> as a numbered list. Rules only, briefly. &lt;staff.csv-ийн эхний
> 11 мөр (толгой + 10 өгөгдлийн мөр)&gt;

## AI-ийн түүхий гаралт (34 дүрэм + closing тэмдэглэл, яг хэвээр)

**Rules for `staff.csv`** (row number = physical file line; header = 1, first data row = 2; as-of = 2026-09-01)

1. **Structure** — header must be exactly the 12 columns in the given order; every data row must have exactly 12 fields; no blank or trailing junk rows.
2. **Row reference** — every violation is reported with its file line number (header counts as line 1).
3. **Placeholder rule (Completeness)** — blank, whitespace-only, `-`, `0`, `мэдээлэл байхгүй`, and misspellings of `байхгүй` all count as *missing*, never as a format error.
4. **No double counting** — one value gets at most one violation; format/validity checks run only when a real value is present.
5. **`staff_id` completeness** — required; placeholder ⇒ Completeness violation.
6. **`staff_id` format** — must match `^S[0-9]{5}$`.
7. **`staff_id` uniqueness** — the same `staff_id` may not be attached to two different `lastname`/`firstname` pairs; the **lower** row is the violation.
8. **One person, one ID (review flag)** — same `lastname`+`firstname`(+`unit_id`) appearing under two different `staff_id`s is flagged for review, not auto-failed (names can legitimately repeat).
9. **`lastname` completeness** — required; placeholder ⇒ Completeness.
10. **`lastname` format** — Cyrillic letters and hyphen only; no leading, trailing, or doubled internal spaces.
11. **`firstname` completeness** — required; placeholder ⇒ Completeness.
12. **`firstname` format** — same rule as `lastname`.
13. **`unit_id` completeness** — required; placeholder ⇒ Completeness.
14. **`unit_id` referential integrity** — must exist in `units.csv` (Accuracy).
15. **`unit_name` completeness** — required; placeholder ⇒ Completeness.
16. **`unit_name` consistency** — must match the `units.csv` name for that `unit_id` **exactly** (case, Cyrillic characters, internal/trailing spaces).
17. **`job_title` completeness** — required; placeholder ⇒ Completeness.
18. **`job_title` domain** — must be one of the 11 allowed titles, exact spelling (Профессор, Дэд профессор, Ахлах багш, Багш, Туслах багш, Мэргэжилтэн, Ахлах мэргэжилтэн, Нягтлан бодогч, Номын санч, Инженер, Менежер).
19. **`education` completeness** — required; placeholder ⇒ Completeness.
20. **`education` domain** — exactly `Бакалавр`, `Магистр`, or `Доктор`.
21. **`email` completeness** — required; placeholder ⇒ Completeness.
22. **`email` format** — exactly one address per cell (no `;`, `,`, spaces, or second `@`), shape `local@domain.tld`.
23. **`ext_phone` optionality** — empty/placeholder is allowed and is **not** a violation.
24. **`ext_phone` format** — when present, exactly 4 digits stored as text; no spaces, `+`, `-`, or parentheses.
25. **`room` optionality** — empty/placeholder is allowed.
26. **`room` format** — when present, exactly 3 digits followed optionally by one lowercase Cyrillic letter (`304`, `321а`).
27. **`hire_date` completeness** — required; placeholder ⇒ Completeness.
28. **`hire_date` format** — `YYYY-MM-DD` and a real calendar date.
29. **`hire_date` range** — must not be later than 2026-09-01.
30. **`updated_at` completeness** — required; placeholder ⇒ Completeness.
31. **`updated_at` format** — `YYYY-MM-DD` and a real calendar date.
32. **`updated_at` timeliness** — `< 2024-09-01` ⇒ stale (Timeliness violation).
33. **Exact duplicate rows** — a row identical to an earlier row in all 12 fields; the **lower** row is the violation.
34. **Whitespace hygiene** — no leading/trailing spaces in any field, and no double spaces inside any text field (applies to every column, reported per field).

Two points the dictionary does not settle (candidates for README "Тодруулах асуулт"): whether `updated_at` must be ≥ `hire_date`, and whether the `email` local part must be derived from the person's name (e.g. S10006 `nyamdorj.b@` vs S10007 `enkhtuyaa.n@` are inconsistent, but the spec never requires it).
