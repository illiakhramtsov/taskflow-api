#!/usr/bin/env python3
"""CA-2: статична перевірка, що кожен мережевий виклик у src/ має явний timeout.
Код виходу 1, якщо знайдено urlopen(...)/requests.*(...)/httpx.*(...) без аргументу timeout."""
import ast
import sys
from pathlib import Path

NETWORK_CALLS = {"urlopen", "get", "post", "put", "patch", "delete", "request"}
NETWORK_MODULES = {"request", "requests", "httpx"}
bad = []
for path in Path(__file__).resolve().parents[1].joinpath("src").rglob("*.py"):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            owner = node.func.value
            owner_name = owner.attr if isinstance(owner, ast.Attribute) else getattr(owner, "id", "")
            if node.func.attr in NETWORK_CALLS and owner_name in NETWORK_MODULES:
                if not any(k.arg == "timeout" for k in node.keywords):
                    bad.append(f"{path.name}:{node.lineno}: {owner_name}.{node.func.attr}() без timeout")
for b in bad:
    print("❌", b)
print("RESULT:", "FAIL" if bad else "PASS — усі зовнішні виклики мають timeout")
sys.exit(1 if bad else 0)
