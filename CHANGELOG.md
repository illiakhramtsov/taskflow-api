# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/), версіонування: [SemVer](https://semver.org/lang/uk/).

## [Unreleased]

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
