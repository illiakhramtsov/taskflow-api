"""Шар доступу до даних (SQLite) та застосування міграцій схеми."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = os.environ.get("TASKFLOW_DB", "taskflow.db")
MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"


@contextmanager
def connect():
    """Відкрити з'єднання (рядки як dict-подібні об'єкти), закомітити й закрити."""
    conn = sqlite3.connect(os.environ.get("TASKFLOW_DB", DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Застосувати всі нові міграції `migrations/NNN_*.up.sql` (версія — PRAGMA user_version)."""
    with connect() as conn:
        current = conn.execute("PRAGMA user_version").fetchone()[0]
        for path in sorted(MIGRATIONS.glob("*.up.sql")):
            version = int(path.name.split("_")[0])
            if version > current:
                conn.executescript(path.read_text(encoding="utf-8") + f"\nPRAGMA user_version = {version};")
