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
