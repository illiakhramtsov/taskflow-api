---
owner: "@taskflow-student"
status: published
review_date: 2027-06-04
tags: [architecture]
---

# SDD — System Design Document: TaskFlow API

> Документ продукту (живий). Описує, **як система влаштована всередині**.
> Де і як вона розгорнута, описано в [ISD](isd.md). Чому вона влаштована саме так, пояснюють [ADR](adr/index.md).

## 1. Призначення та межі системи

TaskFlow API — REST-сервіс для керування задачами: створення, перегляд, зміна статусу та видалення.
Користувачі: фронтенд/CLI-клієнти та інтеграції. Після створення задачі сервіс сповіщає зовнішній вебхук (наприклад, Slack/Telegram-бот).

## 2. C4-діаграма контейнерів

```mermaid
flowchart LR
    user(["👤 Користувач / клієнт API"])
    subgraph TF["TaskFlow API (Docker-контейнер)"]
        api["API Layer · FastAPI · main.py"]
        repo["Repository · repository.py"]
        db_mod["DB Module · db.py"]
        notif["Notifier · notifier.py"]
    end
    sqlite[("SQLite · taskflow.db")]
    hook(["🌐 Зовнішній вебхук · NOTIFY_WEBHOOK_URL"])
    user -- "HTTPS/JSON" --> api
    api --> repo --> db_mod --> sqlite
    api -- "task.created (background)" --> notif -- "HTTP POST, timeout 2s" --> hook
```

## 3. Компоненти

| Компонент | Файл | Відповідальність | Залежності | Розгортання |
|---|---|---|---|---|
| API Layer | `src/taskflow/main.py` | HTTP-маршрути, валідація (Pydantic), єдиний формат помилок `{code, message}` | Repository, Notifier, Models | [ISD §2](isd.md#2-топологія-розгортання) |
| Models | `src/taskflow/models.py` | Схеми `TaskCreate`, `TaskUpdate`, `Task`, `Error` | pydantic | разом з API |
| Repository | `src/taskflow/repository.py` | CRUD-операції над таблицею `tasks`, агрегація `stats()` | DB Module | разом з API |
| DB Module | `src/taskflow/db.py` | Підключення до SQLite, застосування міграцій `migrations/` (`PRAGMA user_version`) | sqlite3, `TASKFLOW_DB` | [ISD §4](isd.md#4-сховища-даних) |
| Notifier | `src/taskflow/notifier.py` | POST подій на зовнішній вебхук у фоновій задачі після відповіді; таймаут `NOTIFY_TIMEOUT_SECONDS` (2 с), збої лише в лог і метрику ([legacy-опис](../legacy/notifier.md)) | `NOTIFY_WEBHOOK_URL` | [ISD §3](isd.md#3-середовища-та-змінні) |

Взаємодія: API Layer → [Repository](#3-компоненти) → [DB Module](#3-компоненти); API Layer → [Notifier](#3-компоненти) (лише для `POST /tasks`).

## 4. Модель даних

```mermaid
erDiagram
    TASKS {
        INTEGER id PK "AUTOINCREMENT"
        TEXT title "NOT NULL, 1..200"
        TEXT description "default ''"
        TEXT status "todo | in_progress | done"
        INTEGER priority "1..5, default 3"
        TEXT due_date "NULL | YYYY-MM-DD (RFC-001)"
        TEXT created_at "UTC ISO-8601"
    }
```

## 5. API-контракти

| Метод | Шлях | Опис | Успіх | Помилки |
|---|---|---|---|---|
| GET | `/health` | Перевірка живості | 200 `{status, version}` | — |
| GET | `/tasks?status=` | Список задач (фільтр за статусом) | 200 `Task[]` | 422 |
| GET | `/tasks/stats` | Агрегована статистика за статусами (`Repository.stats()`) | 200 `{total, by_status}` | — |
| POST | `/tasks` | Створити задачу + подія `task.created` | 201 `Task` | 422 |
| GET | `/tasks/{id}` | Отримати задачу | 200 `Task` | 404 |
| PATCH | `/tasks/{id}` | Часткове оновлення | 200 `Task` | 404, 422 |
| DELETE | `/tasks/{id}` | Видалити задачу | 204 | 404 |

Внутрішній контракт Notifier: `send(event: str, payload: dict) -> bool`, тіло POST: `{"event": "...", "data": {...}}`.

## Пов'язані документи

[ISD](isd.md) · [ADR](adr/index.md) · [API-контракт](../api/index.md) · [Стандарти коду](../developer/code-standards.md)
