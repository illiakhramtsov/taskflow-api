---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [ops, architecture]
---

# ISD — Infrastructure Specification Document: TaskFlow API

> Документ продукту (живий). Описує, **де і на чому система працює**. Внутрішню будову описує [SDD](sdd.md).

## 1. Огляд

Один stateless-контейнер застосунку та файл SQLite на іменованому томі Docker. Збірку й перевірку виконує GitHub Actions.

## 2. Топологія розгортання

| Середовище | Спосіб | Опис |
|---|---|---|
| dev | локально: `uvicorn taskflow.main:app --app-dir src --reload` | файл `taskflow.db` у корені |
| test | GitHub Actions runner (`ubuntu-latest`) | тимчасова БД у `tmp_path` pytest |
| production | `docker compose up -d` на VPS | том `taskflow-data:/data`, порт 8080 на хості → 8000 у контейнері |

Компоненти SDD → розгортання: API Layer, Models, Repository, DB Module і Notifier живуть в одному образі `taskflow-api` (Dockerfile).

## 3. Середовища та змінні

| Змінна | dev | test | production | Опис |
|---|---|---|---|---|
| `TASKFLOW_DB` | `taskflow.db` | `<tmp>/test.db` | `/data/taskflow.db` | шлях до файлу SQLite |
| `NOTIFY_WEBHOOK_URL` | порожньо | порожньо | URL вебхука (секрет у `.env`, не в Git) | адреса сповіщень |

## 4. Сховища даних

SQLite 3, файл на томі `taskflow-data`. Схема створюється під час старту (`init_db`).

## 5. CI/CD-конвеєр

| Стадія | Тригер | Quality Gate |
|---|---|---|
| checkout → setup-python 3.12 → install | push у `main`, pull_request | — |
| `ruff check src tests` | ″ | 0 помилок лінтера |
| `pytest -q` | ″ | 100% тестів зелені |
| (ручний) `docker compose build && up -d` | реліз-тег | health-перевірка `curl localhost:8080/health` = 200 |

## 6. Моніторинг

- Docker `HEALTHCHECK` → `GET /health` кожні 30 с.
- Логи uvicorn: `docker compose logs -f api`.

## 7. Резервне копіювання та відновлення

| Параметр | Значення |
|---|---|
| Що копіюється | файл `/data/taskflow.db` (`sqlite3 .backup`) |
| Розклад | щодня о 02:00 UTC (cron на хості) |
| Зберігання | 14 днів |
| **RPO** | ≤ 24 год (втрачаються зміни з моменту останньої копії) |
| **RTO** | ≤ 30 хв (підняти контейнер + відновити файл БД) |

Порядок відновлення: 1) зупинити `api`; 2) відновити файл БД з копії; 3) `docker compose up -d`; 4) перевірити `GET /health`.

## Пов'язані документи

[SDD](sdd.md) · [ADR-0001 SQLite](adr/0001-use-sqlite-as-storage.md) · [Handover](handover.md)
