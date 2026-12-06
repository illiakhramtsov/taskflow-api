---
owner: "@taskflow-student"
status: published
review_date: 2027-03-06
tags: [ops, runbook]
---

# Каталог алертів моніторингу

Правило: _алерт без runbook — це шум_. Кожен алерт має посилання на runbook, а кожен тригер [RB-001](RB-001.md) відповідає алерту з цього каталогу. Машинна версія правил: `monitoring/alerts.yml` (Prometheus).

| Назва | Умова спрацювання | Серйозність | Відповідальна роль | Runbook |
|---|---|---|---|---|
| `TaskflowDown` | `up{job="taskflow"} == 0` або `/health` ≠ 200 протягом 2 хв | SEV-1 (critical) | черговий L1 → L2 | [RB-001 §3 кроки 1–4](RB-001.md) |
| `TaskflowHigh5xxRate` | частка відповідей 5xx > 5 % за 5 хв | SEV-2 (high) | черговий L1 | [RB-001 §3 кроки 1–3, 5](RB-001.md) |
| `TaskflowHighLatencyP95` | p95 латентності > 300 мс протягом 10 хв | SEV-2 (high) | черговий L1 | [RB-001 §3 кроки 1–2, 5](RB-001.md) |
| `TaskflowWebhookFailures` | > 0 невдалих доставок вебхука за 15 хв | SEV-3 (medium) | розробник-власник Notifier | [RB-001 §3 крок 5](RB-001.md) |
| `TaskflowErrorBudgetBurn` | швидкість спалювання бюджету доступності > 14.4 за 1 год | SEV-2 | tech lead | [SLO: error budget policy](../ops/slo.md) |
