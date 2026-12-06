---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [developer]
---

# Локальне середовище

Вимоги: Python 3.12+, Git, Node.js 18+ (для лінтерів документації), Docker (необов'язково).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt -r requirements-docs.txt
npm install -g @stoplight/spectral-cli markdownlint-cli
```

| Дія | Команда |
|---|---|
| Запустити API | `uvicorn taskflow.main:app --app-dir src --reload` |
| Тести | `pytest -q` |
| Лінтер коду | `ruff check src tests` |
| Сайт документації | `mkdocs serve` → <http://127.0.0.1:8000> |
| Strict-збірка | `mkdocs build --strict` |
| Лінтинг контракту | `spectral lint docs/api/openapi.yaml` |
| Лінтинг розмітки | `markdownlint "docs/**/*.md" README.md` |

Змінні середовища описано в [ISD](../architecture/isd.md).
