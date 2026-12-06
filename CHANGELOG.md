# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/), версіонування: [SemVer](https://semver.org/lang/uk/).

## [Unreleased]

### Fixed

- INC-001: Notifier більше не блокує і не валить `POST /tasks`. Додано таймаут 2 с (`NOTIFY_TIMEOUT_SECONDS`), доставку перенесено у фон після відповіді, збої видно в метриці `failure` (CAPA CA-1).

### Added

- CI-гейт `scripts/check_external_calls.py` і тести на відмову вебхука (CAPA CA-2).

## [1.2.0] — 2026-12-06

### Added

- Необов'язкове поле `due_date` (YYYY-MM-DD) у `Task`, `POST /tasks`, `PATCH /tasks/{id}` ([RFC-001](docs/changes/RFC-001.md)). Additive-зміна, сумісна з клієнтами 1.1.0.
- Міграції схеми `migrations/` та `scripts/migrate.py` (версія в `PRAGMA user_version`); міграція `002_due_date` зворотна.
- Метрики Prometheus `/metrics` (джерело SLI).

### Migrations

- `python scripts/migrate.py up` (схема 1 → 2). Відкат: `python scripts/migrate.py down`.

## [1.1.0] — 2026-12-06

### Added

- `GET /tasks/stats` — статистика задач за статусами.
- Контракт OpenAPI `docs/api/openapi.yaml` (API-first, ADR-0003) та база знань MkDocs.

### Changed

- Усі помилки (400/404/405/422/500) повертаються у форматі `Error {code, message}`.
- `PATCH /tasks/{id}` відхиляє явні `null` у полях (422).
- Docker-публікація на порту 8080.

### Fixed

- 500 Internal Server Error при `taskId` > 2^63−1 (знайдено Schemathesis).

## [1.0.0] — 2026-12-06

### Added

- CRUD задач, вебхук-сповіщення `task.created`, Docker, CI.
