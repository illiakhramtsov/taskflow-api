---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [api]
---

# API: контракт OpenAPI

Єдине джерело істини: [`openapi.yaml`](openapi.yaml) ([ADR-0003](../architecture/adr/0003-api-first-openapi-contract.md)).
Інтерактивна довідка нижче **рендериться безпосередньо з цього файлу** плагіном `swagger-ui-tag`. Розсинхронізуватися з контрактом вона фізично не може, бо окремої копії не існує.

| Перевірка | Інструмент | Поріг |
|---|---|---|
| Якість контракту | `spectral lint docs/api/openapi.yaml` | 0 errors |
| Відповідність живому API | `schemathesis run docs/api/openapi.yaml --url http://localhost:8000` | 0 failures |
| Клієнтський SDK | `openapi-generator-cli generate -i docs/api/openapi.yaml -g python -o sdk-client` | генерація без помилок |

<swagger-ui src="openapi.yaml"/>
