---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [ops]
---

# Handover Package: TaskFlow API

## 1. Реєстр документів паспорта

| Документ | Власник | Цикл | Останній перегляд | Статус актуальності |
|---|---|---|---|---|
| README.md | TaskFlow Student | 90 д | 2026-12-06 | ✅ актуальний (drift-check PASS) |
| docs/sdd.md | TaskFlow Student | 180 д | 2026-12-06 | ✅ актуальний |
| docs/isd.md | TaskFlow Student | 90 д | 2026-12-06 | ✅ актуальний |
| docs/architecture/adr/0001, 0002 | TaskFlow Student | 180 д | 2026-12-06 | ✅ Accepted |
| docs/maintenance.md | TaskFlow Student | 90 д | 2026-12-06 | ✅ актуальний |

Перевірка актуальності: `./scripts/doc_audit.sh && python3 scripts/check_doc_drift.py`.

## 2. Онбординг нового розробника (від README до запуску)

1. Клонувати репозиторій і прочитати `README.md` (≈5 хв).
2. Створити venv і виконати `pip install -r requirements-dev.txt`.
3. Запустити `pytest -q`: усі тести мають бути зелені.
4. Запустити `uvicorn taskflow.main:app --app-dir src --reload` і відкрити `http://localhost:8000/docs`.
5. Прочитати SDD §2–§5 та ADR-0001/0002, перш ніж змінювати код.

## 3. Декларація Bus Factor

| Компонент | Хто розуміє | Bus Factor | Ризик втрати знань | План усунення |
|---|---|---|---|---|
| Notifier (`notifier.py`) | лише автор | **1** | 🔴 високий: немає docstring, тестів і обробки таймаутів, поведінка при недоступному вебхуку невідома | задокументувати «темну зону» (ЛР12), покрити тестом, парне рев'ю |
| CI/CD (`ci.yml`) + Docker | лише автор | 1 | 🟠 середній: описано в ISD, але відновлення ніхто, крім автора, не тренував | спільний restore drill, запис у runbook (ЛР12) |
| API Layer + Repository | автор (+ SDD) | 1 → 2 після SDD | 🟢 низький: повністю описано в SDD, покрито тестами | парне володіння через обов'язкове рев'ю PR |

## 4. Вердикт

Система **умовно перебуває в стані «Always Ready to Handover»**: паспорт (README/SDD/ISD/ADR) актуальний, а онбординг займає 5 кроків. Відкритий ризик — Notifier із Bus Factor = 1. Його закриває план ЛР12 (документування legacy-компонента та CAPA).

## Пов'язані документи

[SDD](sdd.md) · [ISD](isd.md) · [Регламент підтримки](maintenance.md) · [ADR](adr/index.md) · [Локальне середовище](../developer/local-setup.md)
