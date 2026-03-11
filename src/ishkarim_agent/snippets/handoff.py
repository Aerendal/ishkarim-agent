"""
handoff.py — fragmenty kodu z WORK.md dla obszaru agent.

UWAGA: To są fragmenty referencyjne wyekstrahowane z notatek badawczych.
Mogą wymagać dostosowania przed użyciem w produkcji.

Zawiera 1 fragmentów. Każdy poprzedzony komentarzem ze źródłem.
"""
# ruff: noqa
# type: ignore
from __future__ import annotations

# Source: Projektowanie przekazywania zadań między agentami
def execute_loop(repo_root, db, schema, handoff_file, owner,
                 stop_on_failure=True, quiet_hours=(2, 4), max_iterations=100):
    acquire_scope_lock(db, scope="loop", owner=owner)
    try:
        for i in range(max_iterations):
            if is_quiet_hour(quiet_hours):
                time.sleep(60); continue
            result = execute_one(handoff_file, db, schema, owner)
            if result.status == "all_done":
                break
            if stop_on_failure and result.status == "failed":
                break
    finally:
        release_scope_lock(db, scope="loop", owner=owner)
