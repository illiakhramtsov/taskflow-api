#!/usr/bin/env python3
"""Мінімальний мігратор схеми SQLite. Поточна версія схеми зберігається в PRAGMA user_version.

    python scripts/migrate.py up          # застосувати всі нові міграції
    python scripts/migrate.py down        # відкотити останню міграцію
    python scripts/migrate.py status
"""
import os
import sqlite3
import sys
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def versions() -> list[int]:
    return sorted({int(p.name.split("_")[0]) for p in MIGRATIONS.glob("*.up.sql")})


def script(version: int, direction: str) -> str:
    return next(MIGRATIONS.glob(f"{version:03d}_*.{direction}.sql")).read_text(encoding="utf-8")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    conn = sqlite3.connect(os.environ.get("TASKFLOW_DB", "taskflow.db"))
    current = conn.execute("PRAGMA user_version").fetchone()[0]
    if cmd == "up":
        for v in [v for v in versions() if v > current]:
            conn.executescript(script(v, "up") + f"\nPRAGMA user_version = {v};")
            print(f"applied {v:03d}")
    elif cmd == "down" and current > 0:
        conn.executescript(script(current, "down") + f"\nPRAGMA user_version = {current - 1};")
        print(f"reverted {current:03d}")
    print(f"schema version: {conn.execute('PRAGMA user_version').fetchone()[0]} (latest {max(versions())})")
    conn.close()


if __name__ == "__main__":
    main()
