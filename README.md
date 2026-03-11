# ishkarim-agent

> Architektury agentów AI: pamięć, checkpointy, handoff, ledger, pętle autonomiczne.

## Instalacja

```bash
pip install -e projects/ishkarim-agent
```

Lub lokalnie z tego repozytorium:

```bash
cd projects/ishkarim-agent
pip install -e ".[dev]"
```

## Użycie

```python
import ishkarim_agent as m

# Lista dostępnych modułów
print(m.MODULES)

# Wczytaj indeks wiedzy
docs = m.load_knowledge_index()
```

## Obszar tematyczny

Ten projekt agreguje wiedzę z **76 katalogów** obszaru `agent`:

- `5minutowe-skanowanie-priorytetow`
- `AG2 i CrewAI 1.8.0 – długowieczni agenci i pamięć`
- `AI in Games: 2025–26 Highlights`
- `Agent TODO atomowy: kontrolowana ekspansja z plików`
- `Agent TODO w PL: iteracyjny plan działania`
- `Agent TODO z dokumentów architektura i SPEC`
- `Agent zadań atomowych i iteracyjnych`
- `Agent‑memory Martian: fakty atomowe i nagrobki JSON`
- … i 68 więcej (pełna lista w [MODULES.md](MODULES.md))

## Przykładowe źródła

### 5minutowe-skanowanie-priorytetow

# 5minutowe-skanowanie-priorytetow
## 0-Metadane
- Pliki: 1 (niepusty: README.md)
- Tagi: priorytety, skanowanie, produktywność, workflow, GTD, ASCII-alias
- Status: done

### AG2 i CrewAI 1.8.0 – długowieczni agenci i pamięć

# WORK: AG2 i CrewAI 1.8.0 - dlugowieczni agenci i pamiec
## 0-Metadane
- Katalog: AG2 i CrewAI 1.8.0 - dlugowieczni agenci i pamiec
- Pliki: 4 (bez placeholderow; pliki 01-04 zawieraja tresc, 05-60 sa puste)
- Tagi: AG2, AutoGen, CrewAI, A2A, agenci, pamiec, warstwy-pamieci, HITL, offline-first, SQLite, sandbox, audit

### AI in Games: 2025–26 Highlights

# WORK: AI in Games: 2025–26 Highlights
## 0-Metadane
- Katalog: AI in Games: 2025–26 Highlights
- Pliki: 17 (bez placeholderów, z 60 łącznie)
- Tagi: AI-games-survey, taxonomy, LLM-agents, GOAP, HTN, BT, RL, multi-agent, PCG, world-models, Unreal, Unity, offline-deployment


## Struktura projektu

```
ishkarim-agent/
├── pyproject.toml        # installable package
├── README.md
├── MODULES.md            # pełny indeks 76 katalogów-źródeł
├── src/
│   └── ishkarim_agent/
│       ├── __init__.py   # publiczne API
│       ├── utils.py      # wspólne narzędzia
│       └── *.py          # kod wyekstrahowany z WORK.md
├── tests/
│   ├── __init__.py
│   └── test_agent.py
└── docs/
    ├── overview.md
    └── sources.md
```

## Testy

```bash
pytest projects/ishkarim-agent/tests/ -v
```

## Źródło danych

Katalogi źródłowe znajdują się w katalogu głównym repozytorium Ishkarim.
Każdy katalog zawiera `WORK.md` (notatki badawcze) i `TAGS.md` (metadane).

---
*Wygenerowano automatycznie przez `scripts/build_projects.py`*
