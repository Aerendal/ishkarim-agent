# ishkarim-agent

> **Architektura długowiecznych agentów AI — pamięć, handoff, ledger decyzji**

[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)]()
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)]()
[![License](https://img.shields.io/badge/license-MIT-green)]()
[![CPU-only](https://img.shields.io/badge/CPU-only-orange)]()

## Problem, który rozwiązujemy

- Wzorce przekazywania stanu między sesjami agenta (checkpoint/restore)
- Ledger decyzji — każda akcja agenta zapisana z kontekstem i uzasadnieniem
- Handoff między agentami — strukturalne przekazanie zadania z kontekstem

Pełna lista → [docs/PROBLEMS.md](docs/PROBLEMS.md)

## Szybki start

```bash
# Instalacja
pip install -e projects/ishkarim-agent

# Demo (10 sekund)
python projects/ishkarim-agent/demo.py
```

## Użycie w kodzie

```python
import ishkarim_agent as m

# Wszystkie 76 katalogi wiedzy obszaru 'agent'
docs = m.load_knowledge_index()
print(f"{len(docs)} katalogów | obszar: {m.__area__}")

# Narzędzia pomocnicze
from ishkarim_agent.utils import read_work_md, extract_tags, extract_python_blocks
```

## Dla kogo

- Autonomiczny asystent badawczy działający przez wiele dni z pamięcią między sesjami
- Pipeline przetwarzania dokumentów z checkpointami (resume po awarii serwera)
- Multi-agent system do analizy kodu z podziałem ról (reviewer, fixer, tester)

## Dokumentacja

| Plik | Zawartość |
|------|-----------|
| [docs/PROBLEMS.md](docs/PROBLEMS.md) | Co rozwiązuje / czego nie / znane problemy |
| [docs/api.md](docs/api.md) | Dokumentacja API |
| [docs/overview.md](docs/overview.md) | Przegląd obszaru |
| [docs/sources.md](docs/sources.md) | Źródłowe katalogi wiedzy |
| [MODULES.md](MODULES.md) | Pełny indeks 76 katalogów |

## Testy i benchmarki

```bash
# Testy jednostkowe
pytest tests/test_agent.py -v

# Testy domenowe (z prawdziwymi danymi)
pytest tests/test_agent_domain.py -v

# Benchmarki wydajnościowe
python benchmarks/bench_agent.py --quick
```

## Struktura projektu

```
ishkarim-agent/
├── demo.py                    ← uruchom mnie
├── pyproject.toml
├── README.md
├── MODULES.md                 ← 76 katalogów-źródeł
├── docs/
│   ├── PROBLEMS.md            ← co rozwiązuje / czego nie
│   ├── api.md                 ← dokumentacja API
│   ├── overview.md
│   └── sources.md
├── src/ishkarim_agent/
│   ├── __init__.py            ← MODULES list + load_knowledge_index()
│   ├── utils.py               ← read_work_md, extract_tags, extract_python_blocks
│   └── snippets/              ← kod z WORK.md (referencyjny)
├── tests/
│   ├── test_agent.py         ← testy jednostkowe
│   └── test_agent_domain.py  ← testy domenowe
└── benchmarks/
    └── bench_agent.py        ← benchmarki wydajnościowe
```

## Ograniczenia

> ⚠️ To projekt **referencyjny** — wzorce i wiedza, nie gotowa biblioteka produkcyjna.
> Przed wdrożeniem produkcyjnym przeczytaj [docs/PROBLEMS.md](docs/PROBLEMS.md).

---

*Część ekosystemu [Ishkarim](../../README.md) — 76 katalogów wiedzy obszaru `agent`*
*Wygenerowano: 2026-03-11 | `scripts/build_projects.py` + `scripts/enrich_projects.py`*
