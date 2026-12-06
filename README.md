# TaskFlow API

**Що це?** TaskFlow API — REST-сервіс для керування задачами (створення, перегляд, зміна статусу, видалення). Після створення задачі він надсилає подію на зовнішній вебхук.
**Для кого?** Для команд, яким потрібен простий бекенд задач для фронтенду, CLI або чат-бота.

## Швидкий старт (≈5 хвилин)

<!-- --8<-- [start:quickstart] -->

```bash
git clone <repo-url> && cd taskflow-api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn taskflow.main:app --app-dir src --reload
# відкрити http://localhost:8000/docs — інтерактивний Swagger UI
pytest -q   # усі тести мають пройти
```

Запуск у Docker: `docker compose up -d --build`, перевірка: `curl localhost:8080/health` (у Docker сервіс опубліковано на порту 8080).
<!-- --8<-- [end:quickstart] -->

## Основні ендпоінти

| Метод | Шлях | Призначення |
|---|---|---|
| GET | `/health` | перевірка живості |
| GET / POST | `/tasks` | список / створення задач |
| GET | `/tasks/stats` | статистика: загальна кількість задач і розподіл за статусами |
| GET / PATCH / DELETE | `/tasks/{id}` | робота з однією задачею (поле `due_date` — необов'язковий дедлайн) |

## Конфігурація

| Змінна | Призначення | За замовчуванням |
|---|---|---|
| `TASKFLOW_DB` | шлях до файлу SQLite | `taskflow.db` |
| `NOTIFY_WEBHOOK_URL` | вебхук для подій `task.created` (порожньо = вимкнено) | — |
| `NOTIFY_TIMEOUT_SECONDS` | таймаут доставки вебхука, с | `2` |

## Definition of Done для документації

| Що перевіряється | Інструмент | Де запускається |
|---|---|---|
| Контракти API | Spectral (`spectral lint docs/api/openapi.yaml`, 0 errors) | CI `docs` |
| Розмітка | markdownlint | CI `docs` |
| Посилання та навігація | `mkdocs build --strict` | CI `docs` |
| Актуальність | `review_date` з front matter (`scripts/check_review_dates.py`) | CI `docs` |
| Відповідність коду контракту | Schemathesis | локально / перед релізом |

Правила внеску та чек-лист «docs-or-don't-merge» описано в [CONTRIBUTING](docs/developer/contributing.md). Сайт документації: `https://<github-user>.github.io/taskflow-api/`.

## Шлях онбордингу

1. Прочитати цей README → запустити проєкт локально.
2. [Базу знань](docs/index.md) (MkDocs): `mkdocs serve`.
3. [SDD](docs/architecture/sdd.md): компоненти, модель даних і контракти.
4. [ISD](docs/architecture/isd.md): середовища, CI/CD, бекапи, RTO/RPO.
5. [ADR](docs/architecture/adr/index.md): чому обрано SQLite і FastAPI.
6. [Регламент документації](docs/architecture/maintenance.md) та [Handover](docs/architecture/handover.md).
