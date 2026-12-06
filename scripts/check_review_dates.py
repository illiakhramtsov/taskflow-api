#!/usr/bin/env python3
"""Безперервний аудит актуальності документації (ЛР11, Завдання 3, крок 4).

- Перевіряє, що кожна сторінка docs/**/*.md має front matter: owner, status, review_date.
- Виводить перелік сторінок з простроченим review_date та deprecated-сторінок.
Код виходу 1 лише тоді, коли паспорт (front matter) відсутній або некоректний.
Прострочені сторінки — попередження: сигнал власнику, а не блокування релізу.
"""
import datetime as dt
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"draft", "in-review", "published", "deprecated"}
today = dt.date.today()
errors, overdue, deprecated = [], [], []

for page in sorted((ROOT / "docs").rglob("*.md")):
    rel = page.relative_to(ROOT)
    text = page.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append(f"{rel}: немає front matter")
        continue
    meta = yaml.safe_load(text.split("---\n", 2)[1]) or {}
    missing = [k for k in ("owner", "status", "review_date") if k not in meta]
    if missing:
        errors.append(f"{rel}: відсутні поля {missing}")
        continue
    if meta["status"] not in STATUSES:
        errors.append(f"{rel}: недопустимий status '{meta['status']}'")
    review = meta["review_date"]
    if isinstance(review, str):
        review = dt.date.fromisoformat(review)
    if meta["status"] == "deprecated":
        deprecated.append(f"{rel} → {meta.get('superseded_by', '?')}")
    elif review < today:
        overdue.append(f"{rel}: review_date {review} (прострочено на {(today - review).days} дн.), owner {meta['owner']}")

print(f"== Аудит review_date на {today} ==")
print("Прострочені сторінки:" if overdue else "Прострочених сторінок немає.")
for line in overdue:
    print(f"  ⚠️  {line}")
    print(f"::warning file={line.split(':')[0]}::review_date прострочено")
print("Deprecated-сторінки:" if deprecated else "Deprecated-сторінок немає.")
for line in deprecated:
    print(f"  🗄️  {line}")
for line in errors:
    print(f"  ❌ {line}")
sys.exit(1 if errors else 0)
