#!/usr/bin/env python3
"""
demo.py — demo ishkarim-agent

Architektura długowiecznych agentów AI — pamięć, handoff, ledger decyzji

Uruchomienie:
    python projects/ishkarim-agent/demo.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[0] / "src"))
import ishkarim_agent as m

docs = m.load_knowledge_index()
by_maturity = {}
for d in docs:
    by_maturity.setdefault(d["maturity"], []).append(d["name"])

print(f"Obszar: {m.__area__} | {len(docs)} katalogów wiedzy\n")
for mat, names in sorted(by_maturity.items()):
    print(f"  {mat:12s} ({len(names):2d}): {names[0][:60]}...")

