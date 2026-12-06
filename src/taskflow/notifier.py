"""Notifier: доставка подій TaskFlow на зовнішній вебхук (після CAPA INC-001).

Контракт події: ``POST $NOTIFY_WEBHOOK_URL`` з тілом ``{"event": "<name>", "data": {...}}``.

Гарантії надійності (CA-1):
- кожен виклик має явний таймаут ``NOTIFY_TIMEOUT_SECONDS`` (типово 2 с);
- будь-яка помилка мережі чи HTTP **не** пробрасывається у викликача: її записує лог
  і метрика ``taskflow_webhook_deliveries_total{result="failure"}``;
- API викликає ``send`` у фоновій задачі вже після відповіді клієнту, тож вебхук не на критичному шляху;
- конфігурація читається під час кожного виклику, тому рестарт для зміни URL не потрібен.
"""
import json
import logging
import os
import urllib.request

from .metrics import WEBHOOK

log = logging.getLogger("taskflow.notifier")
DEFAULT_TIMEOUT_SECONDS = 2.0


def send(event: str, payload: dict) -> bool:
    """Надіслати подію. Повертає True при успішній доставці, False, якщо вимкнено або помилка."""
    url = os.environ.get("NOTIFY_WEBHOOK_URL", "")
    if not url:
        WEBHOOK.labels("skipped").inc()
        return False
    timeout = float(os.environ.get("NOTIFY_TIMEOUT_SECONDS", DEFAULT_TIMEOUT_SECONDS))
    body = json.dumps({"event": event, "data": payload}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read()
    except Exception as exc:  # noqa: BLE001 — будь-який збій залежності ізолюється
        WEBHOOK.labels("failure").inc()
        log.warning("webhook delivery failed: event=%s error=%s", event, type(exc).__name__)
        return False
    WEBHOOK.labels("success").inc()
    return True
