---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [overview]
---

# TaskFlow API — база знань

REST-сервіс керування задачами. Ця база знань побудована за принципом **Documentation as Code**. Кожна сторінка зберігається в Git, проходить рев'ю власника (CODEOWNERS) і збирається CI у strict-режимі.

## Піраміда документації

| Рівень | Розділ | Питання аудиторії |
|---|---|---|
| 1 | README / ця сторінка | Що це і як запустити? |
| 2 | [Розробникам](developer/contributing.md) | Як приєднатися до розробки? |
| 3 | [API](api/index.md) | Як інтегруватися? |
| 4 | [Архітектура](architecture/sdd.md) | Чому система влаштована саме так? |

## Швидкий старт

Цей розділ вставлено з `README.md` через `pymdownx.snippets`, тому його текст має одне джерело (Single Source of Truth):

--8<-- "README.md:quickstart"
