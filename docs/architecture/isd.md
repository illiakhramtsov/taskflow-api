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
| `NOTIFY_WEBHOOK_URL` | порожньо | порожньо | URL вебхука (секрет у `.env`, не в Git) | адреса сповіщень (читається при кожному виклику) |
| `NOTIFY_TIMEOUT_SECONDS` | 2 | 2 | 2 | таймаут доставки вебхука, с |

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
- Prometheus збирає `GET /metrics` (SLI для [SLO](../ops/slo.md)). Правила алертів: `monitoring/alerts.yml`, [каталог алертів](../runbooks/alerts.md).
- Логи uvicorn: `docker compose logs -f api`.

## 7. Експлуатаційна документація

### 7.1 Розгортання версії

```bash
cd /opt/taskflow-api
git fetch --tags && git checkout v1.2.0            # тег релізу
python scripts/migrate.py up                       # міграції (у 1.2.0: 002_due_date)
./scripts/ops/backup.sh                             # бекап перед будь-яким деплоєм
docker compose up -d --build api
for i in $(seq 1 12); do curl -fsS localhost:8080/health && break; sleep 5; done   # health-перевірка ≤ 60 с
```

Деплой вважається невдалим, якщо `/health` не повернув 200 за 60 с. Тоді виконується відкат за [RB-001 крок 3](../runbooks/RB-001.md).

### 7.2 Оновлення з міграціями

1. Прочитати розділ релізу в `CHANGELOG.md`: там перелічено міграції (`migrations/NNN_*.up.sql`).
2. Зробити бекап (`scripts/ops/backup.sh`).
3. Застосувати міграції: `python scripts/migrate.py up` (ідемпотентно, версія зберігається в `PRAGMA user_version`).
4. Задеплоїти застосунок (§7.1). Відкат: `python scripts/migrate.py down` → попередній тег.

### 7.3 Відновлення після відмови

Порядок підняття з урахуванням залежностей: **1) сховище (том і файл SQLite, `integrity_check`) → 2) застосунок `api` → 3) перевірка `/health` і `/metrics` → 4) зовнішній вебхук (необов'язкова залежність, можна вмикати останнім)**. Детальні кроки описано в [RB-001](../runbooks/RB-001.md).

### 7.4 Цільові RTO / RPO (з розрахунком)

| Етап відновлення | Час |
|---|---|
| Виявлення: алерт `TaskflowDown` (`for: 2m`) | 2 хв |
| Реакція чергового (L1, неробочий час) | 5 хв |
| Діагностика (RB-001 крок 1) | 3 хв |
| Найгірший сценарій: відновлення БД (RB-001 крок 4; restore drill: копіювання 0.05 с, процедура разом з перевірками ≈ 10 хв) | 15 хв |
| Верифікація | 5 хв |
| **RTO (сума)** | **30 хв** |

**RPO = інтервал між бекапами = 6 год.** Повні копії знімаються кожні 6 год, тож у найгіршому разі втрачаються зміни за останні 6 год. Для навчального сервісу задач цей рівень погоджено з власником продукту як прийнятний.

### 7.5 Політика резервного копіювання (backup policy)

| Параметр | Значення |
|---|---|
| Обсяг даних | ≈ 100 байт/задача: 500 задач = 48 КБ файл; прогноз на рік (100 тис. задач) ≈ 10 МБ |
| Тип і розклад | **повна** онлайн-копія SQLite (`backup.sh`, API `sqlite3.backup`) кожні 6 год (`0 */6 * * *`). **Інкрементна** передача поза майданчик: `rclone copy` відправляє лише нові файли раз на добу |
| Retention | локально 14 днів (56 копій), поза майданчиком 90 днів (щоденні) |
| Шифрування | AES-256-CBC + PBKDF2 (`openssl enc`), ключ `BACKUP_PASSPHRASE` у сейфі секретів. Контрольна сума SHA-256 для кожної копії |
| **Правило 3-2-1** | **3 копії**: робоча БД на томі + локальна копія + копія поза майданчиком. **2 типи носіїв**: Docker-том на системному диску + окремий блочний диск `/backups`. **1 поза майданчиком**: об'єктне сховище S3-сумісне (інший регіон) |

### 7.6 Restore drill (тестове відновлення)

Резервна копія, відновлення з якої ніколи не перевірялося, резервною копією не вважається. Тому drill виконується **щомісяця і після кожної зміни схеми**:

```bash
DB=/data/taskflow.db ./scripts/ops/restore_drill.sh
```

Скрипт знімає еталон (кількість рядків, хеш даних, `PRAGMA integrity_check`), робить бекап, перевіряє SHA-256, відновлює копію в ізольований каталог і порівнює еталони. Останній прогін (2026-12-06, 500 задач): **PASS**, хеш `9787aca8122056e7` збігся, integrity `ok`, відновлення даних 0.05 с при бюджеті RTO 1 800 с.

## Пов'язані документи

[SDD](sdd.md) · [ADR-0001 SQLite](adr/0001-use-sqlite-as-storage.md) · [Handover](handover.md) · [RB-001](../runbooks/RB-001.md) · [SLO](../ops/slo.md)
