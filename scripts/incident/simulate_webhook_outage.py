#!/usr/bin/env python3
"""Контрольована симуляція інциденту INC-001 на legacy-компоненті Notifier.

Сценарій «завислий вебхук»: зовнішній сервіс приймає TCP-з'єднання, але ніколи не відповідає.
Сценарій «відмова вебхука»: порт вебхука закритий (connection refused).
Скрипт піднімає TaskFlow API з NOTIFY_WEBHOOK_URL на цю залежність, генерує навантаження
і пише хронологію в UTC. Використання: python3 scripts/incident/simulate_webhook_outage.py [hang|refused]
"""
import concurrent.futures as cf
import datetime as dt
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

MODE = sys.argv[1] if len(sys.argv) > 1 else "hang"
API_PORT, HOOK_PORT = 8790, 8791
BASE = f"http://127.0.0.1:{API_PORT}"
log_lines = []


def log(msg: str) -> None:
    line = f"{dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%S')} UTC | {msg}"
    log_lines.append(line)
    print(line, flush=True)


def blackhole_server(stop: threading.Event) -> None:
    """Приймає з'єднання і тримає їх відкритими, не відповідаючи (імітація завислого вебхука)."""
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", HOOK_PORT))
    srv.listen(512)
    srv.settimeout(0.5)
    held = []
    while not stop.is_set():
        try:
            conn, _ = srv.accept()
            held.append(conn)
        except socket.timeout:
            pass
    for c in held:
        c.close()
    srv.close()


def call(method: str, path: str, body: dict | None = None, timeout: float = 5.0) -> tuple[str, float]:
    t0 = time.perf_counter()
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code = str(r.status)
    except urllib.error.HTTPError as e:
        code = str(e.code)
    except Exception as e:  # таймаут клієнта / розрив
        code = type(e).__name__
    return code, time.perf_counter() - t0


def main() -> None:
    stop = threading.Event()
    if MODE == "hang":
        threading.Thread(target=blackhole_server, args=(stop,), daemon=True).start()
    db = tempfile.mktemp(suffix=".db")
    env = dict(os.environ, TASKFLOW_DB=db, NOTIFY_WEBHOOK_URL=f"http://127.0.0.1:{HOOK_PORT}/hook")
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "taskflow.main:app", "--app-dir", "src",
                            "--port", str(API_PORT), "--log-level", "warning"], env=env)
    time.sleep(2)
    try:
        log(f"T0 baseline: GET /health -> {call('GET', '/health')}")
        log(f"Інжекція збою: вебхук у режимі '{MODE}' ({env['NOTIFY_WEBHOOK_URL']})")
        n = 60
        with cf.ThreadPoolExecutor(max_workers=n) as pool:
            futs = [pool.submit(call, "POST", "/tasks", {"title": f"load {i}"}, 5.0) for i in range(n)]
            time.sleep(3)
            h = call("GET", "/health", timeout=3.0)
            log(f"Під час навантаження: GET /health -> {h[0]} за {h[1]:.2f} с")
            results = [f.result() for f in futs]
        codes = {}
        for c, _ in results:
            codes[c] = codes.get(c, 0) + 1
        avg = sum(t for _, t in results) / len(results)
        log(f"POST /tasks × {n}: розподіл результатів {codes}, середній час {avg:.2f} с")
        try:
            with urllib.request.urlopen(BASE + "/tasks/stats", timeout=3) as r:
                by = json.loads(r.read())
        except Exception as e:
            by = type(e).__name__
        log(f"Фактично створено задач у БД: {by} (клієнти отримали успіх: {codes.get('201', 0)})")
        try:
            with urllib.request.urlopen(BASE + "/metrics", timeout=3) as r:
                m = [ln for ln in r.read().decode().splitlines()
                     if ln.startswith(("taskflow_http_requests_total{method=\"POST\"", "taskflow_webhook"))]
            log("Метрики: " + "; ".join(m))
        except Exception as e:
            log(f"Метрики недоступні: {type(e).__name__}")
    finally:
        stop.set()
        api.terminate()
        api.wait(timeout=10)
        log("Симуляцію завершено, процеси зупинено")


if __name__ == "__main__":
    main()
