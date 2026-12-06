#!/usr/bin/env python3
"""Граф знань бази docs/ (ті самі ребра, що бачить Obsidian Graph View):
вузли — сторінки .md, ребра — внутрішні посилання. Перевіряє зв'язність (немає «островів»)
і малює docs-graph.png. Використання: python3 scripts/kb_graph.py"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402

ROOT = Path(__file__).resolve().parents[1] / "docs"
LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")
TAG_COLOR = {"architecture": "#4C72B0", "adr": "#8172B2", "api": "#55A868", "ops": "#C44E52",
             "developer": "#DD8452", "overview": "#937860"}

g = nx.Graph()
tags = {}
for page in ROOT.rglob("*.md"):
    name = str(page.relative_to(ROOT))
    text = page.read_text(encoding="utf-8")
    m = re.search(r"^tags: \[([^\]]*)\]", text, re.M)
    tags[name] = [t.strip() for t in m.group(1).split(",")] if m else []
    g.add_node(name)
    for target in LINK.findall(text):
        dst = (page.parent / target).resolve()
        if dst.is_relative_to(ROOT) and dst.exists():
            g.add_edge(name, str(dst.relative_to(ROOT)))

comps = list(nx.connected_components(g))
print(f"Вузлів: {g.number_of_nodes()}, ребер: {g.number_of_edges()}, компонент зв'язності: {len(comps)}")
for n in sorted(g.nodes):
    print(f"  {n:55s} ступінь={g.degree(n)}  теги={tags[n]}")
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(g, seed=7, k=0.9)
colors = [TAG_COLOR.get((tags[n] or ["overview"])[-1 if "adr" in tags[n] else 0], "#999") for n in g.nodes]
nx.draw_networkx(g, pos, node_color=colors, node_size=900, font_size=7, edge_color="#bbb",
                 labels={n: n.replace("architecture/", "arch/").replace(".md", "") for n in g.nodes})
plt.title("Граф знань TaskFlow docs/ (колір = тег)")
plt.axis("off")
plt.tight_layout()
plt.savefig("docs-graph.png", dpi=130)
print("RESULT:", "PASS — граф зв'язний, островів немає" if len(comps) == 1 else f"FAIL — острови: {comps[1:]}")
sys.exit(0 if len(comps) == 1 else 1)
