"""Тести на відмову зовнішньої залежності (INC-001). Вимога: збій вебхука не впливає на API."""
import socket
import threading
import time

import pytest

from taskflow import notifier

INC001 = pytest.mark.xfail(strict=True, reason="INC-001: Notifier блокує/валить запит (до виконання CAPA)")


def _closed_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


@pytest.fixture()
def blackhole():
    """Вебхук, що приймає з'єднання і ніколи не відповідає."""
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(16)
    held, stop = [], threading.Event()

    def loop():
        srv.settimeout(0.2)
        while not stop.is_set():
            try:
                held.append(srv.accept()[0])
            except OSError:
                pass

    threading.Thread(target=loop, daemon=True).start()
    yield f"http://127.0.0.1:{srv.getsockname()[1]}/hook"
    stop.set()
    for c in held:
        c.close()
    srv.close()


def _point_webhook(monkeypatch, url):
    monkeypatch.setenv("NOTIFY_WEBHOOK_URL", url)
    monkeypatch.setattr(notifier, "URL", url, raising=False)


@INC001
def test_refused_webhook_does_not_fail_request(client, monkeypatch):
    _point_webhook(monkeypatch, f"http://127.0.0.1:{_closed_port()}/hook")
    r = client.post("/tasks", json={"title": "refused"})
    assert r.status_code == 201


@INC001
def test_hanging_webhook_is_bounded_by_timeout(client, monkeypatch, blackhole):
    _point_webhook(monkeypatch, blackhole)
    monkeypatch.setenv("NOTIFY_TIMEOUT_SECONDS", "1")
    result = {}

    def call():
        t0 = time.perf_counter()
        result["status"] = client.post("/tasks", json={"title": "hang"}).status_code
        result["elapsed"] = time.perf_counter() - t0

    th = threading.Thread(target=call, daemon=True)
    th.start()
    th.join(timeout=4)
    assert not th.is_alive(), "запит завис: немає таймауту на виклик вебхука"
    assert result["status"] == 201 and result["elapsed"] < 3
