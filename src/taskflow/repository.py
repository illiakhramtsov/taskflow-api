"""Репозиторій задач: CRUD-операції над таблицею tasks."""
from .db import connect

FIELDS = ("title", "description", "status", "priority")


def list_tasks(status: str | None = None) -> list[dict]:
    with connect() as c:
        if status:
            rows = c.execute("SELECT * FROM tasks WHERE status=? ORDER BY id", (status,)).fetchall()
        else:
            rows = c.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def get_task(task_id: int) -> dict | None:
    with connect() as c:
        row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return dict(row) if row else None


def create_task(title: str, description: str, priority: int) -> dict:
    with connect() as c:
        cur = c.execute("INSERT INTO tasks(title, description, priority) VALUES (?,?,?)",
                        (title, description, priority))
        task_id = cur.lastrowid
    return get_task(task_id)


def update_task(task_id: int, changes: dict) -> dict | None:
    changes = {k: v for k, v in changes.items() if k in FIELDS and v is not None}
    if changes:
        sets = ", ".join(f"{k}=?" for k in changes)
        with connect() as c:
            c.execute(f"UPDATE tasks SET {sets} WHERE id=?", (*changes.values(), task_id))
    return get_task(task_id)


def delete_task(task_id: int) -> bool:
    with connect() as c:
        cur = c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return cur.rowcount > 0
