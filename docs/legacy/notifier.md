---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [architecture, legacy]
---

# Legacy-компонент: Notifier (`src/taskflow/notifier.py`)

**Чому саме він.** В аудиті ЛР10 Notifier мав найгіршу документацію. У коді був лише коментар `# TODO: document`, docstring і тести були відсутні, Bus Factor = 1 ([handover](../architecture/handover.md)). Нижче наведено знання, відновлені аналізом коду та запусками (міні-реверс-інжиніринг, стан на коміт `v1.2.0`, тобто **до** CAPA). Поточну поведінку після CAPA описано в docstring модуля та в [CAPA](../incidents/CAPA-INC-001.md).

Рівні довіри: **verified** означає перевірено інструментально (читання коду, тест або запуск); **assumed** означає гіпотезу, яку ще треба перевірити.

## 1. Граф залежностей

```mermaid
flowchart LR
    main["main.create_task()<br/>POST /tasks"] -->|"send('task.created', task)<br/>синхронно, у потоці запиту"| send["notifier.send(evt, payload)"]
    env[("os.environ<br/>NOTIFY_WEBHOOK_URL")] -->|"читається ОДИН раз<br/>під час імпорту модуля"| send
    send -->|"urllib.request.urlopen(req)<br/>БЕЗ timeout"| hook(["Зовнішній вебхук"])
    send -->|"WEBHOOK{result}"| metrics["metrics.WEBHOOK"]
```

| Напрям | Хто | Довіра |
|---|---|---|
| Викликає Notifier | лише `main.create_task()` (`grep -rn "notifier\." src`) | verified |
| Notifier викликає | `urllib.request.urlopen` (stdlib), `metrics.WEBHOOK` | verified |
| Конфігурація | `NOTIFY_WEBHOOK_URL`: читається при імпорті, тож зміна змінної потребує рестарту процесу | verified (код, рядок `URL = os.environ.get(...)` на рівні модуля) |

## 2. Формат даних

Запит: `POST <NOTIFY_WEBHOOK_URL>`, `Content-Type: application/json`, тіло:

```json
{"event": "task.created", "data": {"id": 1, "title": "...", "description": "", "status": "todo", "priority": 3, "due_date": null, "created_at": "2026-12-06T21:00:00Z"}}
```

| Твердження | Довіра |
|---|---|
| Подія надсилається лише для `task.created`, для update/delete подій немає | verified (код) |
| Тіло відповіді вебхука ігнорується, статус не перевіряється | verified (код) |
| HTTP 4xx/5xx від вебхука піднімає `HTTPError` і валить запит клієнта в 500 | verified (поведінка `urlopen`; той самий шлях, що й `ConnectionRefusedError` у симуляції INC-001) |
| Повторних спроб (retry) і черги немає: подія при збої втрачається | verified (код) |
| Таймаут не задано, тому виклик може блокувати потік необмежено довго | verified (симуляція INC-001: 60/60 запитів висіли > 5 с) |
| Отримувачі вебхука (Slack/Telegram-бот) ідемпотентні до дублікатів | **assumed**: контракту з отримувачем немає |
| Метрика `result="failure"` інкрементується при збої | verified: **НЕ інкрементується** (виняток вилітає до рядка лічильника), тому алерт `TaskflowWebhookFailures` сліпий |

## 3. Призначення ключових методів

| Метод | Призначення | Довіра |
|---|---|---|
| `send(evt, payload) -> bool` | Серіалізує подію в JSON і синхронно надсилає POST. Повертає `False`, якщо URL не задано, і `True` після відповіді. При мережевій помилці кидає виняток | verified |

## 4. Реєстр технічного боргу та ризиків

| ID | Тип боргу | Опис | Наслідки | Оцінка | Статус після CAPA |
|---|---|---|---|---|---|
| TD-1 | architecture | Синхронний виклик зовнішньої системи в потоці HTTP-запиту, без ізоляції (bulkhead) | Завислий вебхук вичерпує пул потоків, і **весь API** стає недоступним (INC-001) | 🔴 критичний | 🟡 частково (CA-1: фон), повністю — PA-1 |
| TD-2 | code | `urlopen` без `timeout`, винятки не обробляються | Невизначено довге блокування; 500 у відповідь на вже збережену задачу | 🔴 критичний | ✅ CA-1 |
| TD-3 | code | Подія після коміту БД: при збої клієнт отримує 500, хоча задачу створено | «Фантомні» записи, дублікати при повторах клієнта (INC-001: 60 × 500, 60 рядків у БД) | 🟠 високий | ✅ CA-1 (подія після відповіді 201) |
| TD-4 | test | Жодного тесту на Notifier і на відмову залежності | Регресії не виявляються в CI | 🟠 високий | ✅ CA-2 (тести на відмову) |
| TD-5 | documentation | Немає docstring і опису контракту події | Bus Factor = 1 | 🟡 середній (закрито цим документом) | ✅ цей документ + docstring |
| TD-6 | code | URL читається при імпорті | Зміна конфігурації потребує рестарту, що неочевидно для чергового | 🟢 низький | ✅ CA-1 |

Пов'язані документи: [CAPA](../incidents/CAPA-INC-001.md) · [INC-001](../incidents/INC-001.md) · [SDD](../architecture/sdd.md) · [RB-001](../runbooks/RB-001.md)
