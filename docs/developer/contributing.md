---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [developer]
---

# Як долучитися до розробки (CONTRIBUTING)

1. Підготуйте [локальне середовище](local-setup.md).
2. Створіть гілку `feat/<коротка-назва>` або `fix/<...>` від `main`.
3. Дотримуйтесь [стандартів коду](code-standards.md).
4. Відкрийте Pull Request. Рев'юера з `CODEOWNERS` буде призначено автоматично.

## Повідомлення комітів

Використовуйте [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `ci:`, `chore:`, `ops:`.

## Definition of Done: «docs-or-don't-merge»

PR, що змінює **публічну поведінку** (новий ендпоінт, формат відповіді, конфігурацію, розгортання), **не зливається**, доки не виконано всі пункти:

- [ ] оновлено `docs/` (SDD / ISD / runbook, якщо зачеплено);
- [ ] оновлено контракт `docs/api/openapi.yaml`, а `spectral lint` дає 0 errors;
- [ ] додано запис у `CHANGELOG.md` (розділ `Unreleased`);
- [ ] `review_date` зачеплених сторінок посунуто на новий цикл;
- [ ] конвеєр `docs` зелений (markdownlint + `mkdocs build --strict`);
- [ ] власник документа (CODEOWNERS) схвалив зміни.

## Definition of Done: інтеграції з зовнішніми системами (CAPA INC-001)

PR, що додає або змінює виклик зовнішньої системи (HTTP, вебхук, стороннє API), додатково вимагає:

- [ ] явний `timeout` на кожному виклику (перевіряє `scripts/check_external_calls.py` у CI);
- [ ] виклик не стоїть на критичному шляху запиту (фонова задача / черга), і збій не змінює відповідь клієнту;
- [ ] тест на відмову залежності (refused + hang) у `tests/`;
- [ ] метрика збою і алерт у [каталозі](../runbooks/alerts.md) з посиланням на runbook;
- [ ] короткий аналіз режимів відмови в описі PR (що буде, якщо залежність лежить / відповідає повільно / повертає 5xx).

Повʼязані документи: [регламент підтримки](../architecture/maintenance.md), [SDD](../architecture/sdd.md), [процедура відновлення](../architecture/isd.md#73-відновлення-після-відмови).
