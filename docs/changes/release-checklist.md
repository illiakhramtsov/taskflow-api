---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [change, ops]
---

# Release Checklist (go/no-go): v1.2.0

| # | Критерій | Доказ | Статус |
|---|---|---|---|
| 1 | Тести зелені | `pytest -q`: 8 passed (з них 3 нові `test_due_date_*` / `test_migration_reversible`); `ruff`: 0 помилок | ✅ GO |
| 2 | Контракт валідний і відповідає коду | Spectral: 0 errors; Schemathesis на контракті 1.2.0: 0 failures | ✅ GO |
| 3 | Міграції перевірені на staging | `migrate.py up/down` на копії БД, тест `test_migration_reversible`; restore drill на схемі v2: PASS | ✅ GO |
| 4 | Документація і CHANGELOG оновлені (DoD ЛР11) | SDD (ER: `due_date`), README, ISD §7.1–7.2, `CHANGELOG.md` [1.2.0], `mkdocs build --strict`: OK | ✅ GO |
| 5 | Моніторинг і алерти налаштовані | `/metrics` віддає SLI; `monitoring/alerts.yml` (5 правил) | ✅ GO |
| 6 | Runbook відкату під рукою | [RFC-001 §4](RFC-001.md#4-план-відкату), [RB-001](../runbooks/RB-001.md) | ✅ GO |
| 7 | Комунікація підготовлена | Нотатка для клієнтів: «нове необов'язкове поле `due_date`, зворотно сумісно» (розділ CHANGELOG) | ✅ GO |
| 8 | Error budget дозволяє реліз | availability: витрачено 0 з 216 хв, freeze не діє | ✅ GO |

**Рішення: GO.**

> Примітка процесу. Перший прогін `mkdocs build --strict` після коміту RFC зупинив збірку: на цю сторінку посилалися RFC та протокол CCB, а сама вона ще не існувала. Тег `v1.2.0` поставлено лише після цього коміту, тобто після виконання DoD.

## Ланцюг простежуваності релізу

```mermaid
flowchart LR
    R["Вимога<br/>дедлайни задач"] --> RFC["RFC-001<br/>CCB: погоджено з умовами"]
    RFC --> C["Коміти<br/>7fba616 docs(change)<br/>378dd45 feat(tasks)"]
    C --> T["Тести<br/>test_due_date_*<br/>test_migration_reversible<br/>Schemathesis 0 failures"]
    T --> CL["CHANGELOG<br/>[1.2.0]"]
    CL --> TAG["Git-тег<br/>v1.2.0"]
    TAG --> A["Артефакт<br/>taskflow-api-1.2.0.tar.gz<br/>+ Docker-образ taskflow-api:1.2.0"]
```

| Ланка | Ідентифікатор |
|---|---|
| Вимога | Запит клієнтів «дедлайн задачі» → [RFC-001 §1](RFC-001.md) |
| RFC | [RFC-001](RFC-001.md), [протокол CCB](CCB-2026-12-06.md) |
| Коміти | `docs(change): RFC-001 ...`, `feat(tasks): add optional due_date (RFC-001)`, `docs(release): ...` |
| Тести | `tests/test_tasks.py::test_due_date_*`, `::test_migration_reversible` |
| CHANGELOG | `CHANGELOG.md` → `## [1.2.0]` |
| Тег | `v1.2.0` (annotated) |
| Артефакт | `git archive v1.2.0` → `taskflow-api-1.2.0.tar.gz` (SHA-256 у звіті), образ збирається з тегу командою `docker build -t taskflow-api:1.2.0 .` |
