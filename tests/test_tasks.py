def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_crud_cycle(client):
    r = client.post("/tasks", json={"title": "Write SDD", "priority": 2})
    assert r.status_code == 201
    tid = r.json()["id"]
    assert client.get(f"/tasks/{tid}").json()["title"] == "Write SDD"
    r = client.patch(f"/tasks/{tid}", json={"status": "done"})
    assert r.json()["status"] == "done"
    assert len(client.get("/tasks", params={"status": "done"}).json()) == 1
    assert client.delete(f"/tasks/{tid}").status_code == 204
    r = client.get(f"/tasks/{tid}")
    assert r.status_code == 404 and r.json()["code"] == "404"


def test_validation(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422
    assert client.post("/tasks", json={"title": "x", "priority": 9}).status_code == 422


def test_stats(client):
    client.post("/tasks", json={"title": "a"})
    r = client.get("/tasks/stats")
    assert r.status_code == 200
    assert r.json() == {"total": 1, "by_status": {"todo": 1, "in_progress": 0, "done": 0}}


def test_metrics_exposed(client):
    client.get("/health")
    body = client.get("/metrics").text
    assert 'taskflow_http_requests_total{method="GET",route="/health",status="200"}' in body


def test_due_date_create_update_clear(client):
    tid = client.post("/tasks", json={"title": "deadline", "due_date": "2026-12-31"}).json()["id"]
    assert client.get(f"/tasks/{tid}").json()["due_date"] == "2026-12-31"
    assert client.patch(f"/tasks/{tid}", json={"due_date": "2027-01-15"}).json()["due_date"] == "2027-01-15"
    assert client.patch(f"/tasks/{tid}", json={"due_date": None}).json()["due_date"] is None


def test_due_date_validation_and_backward_compat(client):
    assert client.post("/tasks", json={"title": "x", "due_date": "31.12.2026"}).status_code == 422
    assert client.post("/tasks", json={"title": "x", "due_date": 0}).status_code == 422  # Schemathesis
    r = client.post("/tasks", json={"title": "old client"})   # клієнт 1.1.0 без due_date
    assert r.status_code == 201 and r.json()["due_date"] is None


def test_migration_reversible(tmp_path, monkeypatch):
    import sqlite3
    import subprocess
    import sys
    db = tmp_path / "m.db"
    env = {"TASKFLOW_DB": str(db), "PATH": ""}
    run = lambda cmd: subprocess.run([sys.executable, "scripts/migrate.py", cmd], env=env, check=True)  # noqa: E731
    run("up")
    cols = [r[1] for r in sqlite3.connect(db).execute("PRAGMA table_info(tasks)")]
    assert "due_date" in cols
    run("down")
    cols = [r[1] for r in sqlite3.connect(db).execute("PRAGMA table_info(tasks)")]
    assert "due_date" not in cols
