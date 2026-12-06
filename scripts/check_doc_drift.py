#!/usr/bin/env python3
"""Перевірка дрейфу документації: чи знають README / SDD про всі реальні маршрути API,
і чи збігається опублікований порт у docker-compose з ISD. Код виходу 1 = дрейф (FAIL)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from taskflow.main import app  # noqa: E402

routes = sorted({r.path for r in app.routes if getattr(r, "include_in_schema", False)})
docs = {"README.md (новачок, бізнес)": ROOT / "README.md",
        "docs/architecture/sdd.md (розробники, QA)": ROOT / "docs/architecture/sdd.md"}
problems = 0
for audience, path in docs.items():
    text = path.read_text(encoding="utf-8")
    # параметри шляху порівнюємо без імені: /tasks/{task_id} == /tasks/{id}
    missing = [p for p in routes
               if not re.search("`" + re.sub(r"\\\{[^}]*\\\}", r"\\{[^}]+\\}", re.escape(p)) + r"[`?\s]", text)]
    status = "PASS" if not missing else "FAIL"
    problems += bool(missing)
    print(f"[{status}] {audience}: незадокументовані маршрути: {missing or '—'}")

compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
port = re.search(r'"(\d+):8000"', compose).group(1)
isd = (ROOT / "docs/architecture/isd.md").read_text(encoding="utf-8")
ok = f"порт {port}" in isd
problems += not ok
print(f"[{'PASS' if ok else 'FAIL'}] docs/architecture/isd.md (DevOps): опублікований порт compose = {port}, в ISD {'є' if ok else 'НЕМАЄ'}")
print("RESULT:", "PASS" if problems == 0 else f"FAIL ({problems} розбіжн.)")
sys.exit(1 if problems else 0)
