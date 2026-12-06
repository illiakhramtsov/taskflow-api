"""Репозиторій задач: CRUD-операції та агрегація над таблицею `tasks`."""
from .db import connect

FIELDS = ("title", "description", "status", "priority", "due_date")


def list_tasks(status: str | None = None) -> list[dict]:
    """Повернути всі задачі (за потреби з фільтром за статусом), відсортовані за id."""
    with connect() as c:
        if status:
            rows = c.execute("SELECT * FROM tasks WHERE status=? ORDER BY id", (status,)).fetchall()
        else:
            rows = c.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def get_task(task_id: int) -> dict | None:
    """Повернути задачу за id або None."""
    with connect() as c:
        row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return dict(row) if row else None


def create_task(title: str, description: str, priority: int, due_date: str | None = None) -> dict:
    """Вставити нову задачу та повернути її."""
    with connect() as c:
        cur = c.execute("INSERT INTO tasks(title, description, priority, due_date) VALUES (?,?,?,?)",
                        (title, description, priority, due_date))
        task_id = cur.lastrowid
    return get_task(task_id)


def update_task(task_id: int, changes: dict) -> dict | None:
    """Оновити лише передані поля задачі."""
    changes = {k: v for k, v in changes.items() if k in FIELDS}
    if changes:
        sets = ", ".join(f"{k}=?" for k in changes)
        with connect() as c:
            c.execute(f"UPDATE tasks SET {sets} WHERE id=?", (*changes.values(), task_id))
    return get_task(task_id)


def delete_task(task_id: int) -> bool:
    """Видалити задачу; True, якщо рядок існував."""
    with connect() as c:
        cur = c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return cur.rowcount > 0


def stats() -> dict:
    """Кількість задач загалом і за статусами."""
    with connect() as c:
        rows = c.execute("SELECT status, COUNT(*) AS n FROM tasks GROUP BY status").fetchall()
    by_status = {"todo": 0, "in_progress": 0, "done": 0} | {r["status"]: r["n"] for r in rows}
    return {"total": sum(by_status.values()), "by_status": by_status}
