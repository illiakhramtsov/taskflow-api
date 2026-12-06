# TaskFlow API

**Що це?** TaskFlow API — REST-сервіс для керування задачами (створення, перегляд, зміна статусу, видалення). Після створення задачі він надсилає подію на зовнішній вебхук.
**Для кого?** Для команд, яким потрібен простий бекенд задач для фронтенду, CLI або чат-бота.

## Швидкий старт (≈5 хвилин)

```bash
git clone <repo-url> && cd taskflow-api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn taskflow.main:app --app-dir src --reload
# відкрити http://localhost:8000/docs — інтерактивний Swagger UI
pytest -q   # 3 тести мають пройти
```

Запуск у Docker: `docker compose up -d --build`, перевірка: `curl localhost:8080/health` (у Docker сервіс опубліковано на порту 8080).

## Основні ендпоінти

| Метод | Шлях | Призначення |
|---|---|---|
| GET | `/health` | перевірка живості |
| GET / POST | `/tasks` | список / створення задач |
| GET | `/tasks/stats` | статистика: загальна кількість задач і розподіл за статусами |
| GET / PATCH / DELETE | `/tasks/{id}` | робота з однією задачею |

## Конфігурація

| Змінна | Призначення | За замовчуванням |
|---|---|---|
| `TASKFLOW_DB` | шлях до файлу SQLite | `taskflow.db` |
| `NOTIFY_WEBHOOK_URL` | вебхук для подій `task.created` (порожньо = вимкнено) | — |

## Шлях онбордингу

1. Прочитати цей README → запустити проєкт локально.
2. [SDD](docs/sdd.md): компоненти, модель даних і контракти.
3. [ISD](docs/isd.md): середовища, CI/CD, бекапи, RTO/RPO.
4. [ADR](docs/architecture/adr/): чому обрано SQLite і FastAPI.
5. [Регламент документації](docs/maintenance.md) та [Handover](docs/handover.md).
