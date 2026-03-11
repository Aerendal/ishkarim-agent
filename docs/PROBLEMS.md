# PROBLEMS — ishkarim-agent

> Architektura długowiecznych agentów AI — pamięć, handoff, ledger decyzji

## ✅ Co ten projekt rozwiązuje

- ✅ Wzorce przekazywania stanu między sesjami agenta (checkpoint/restore)
- ✅ Ledger decyzji — każda akcja agenta zapisana z kontekstem i uzasadnieniem
- ✅ Handoff między agentami — strukturalne przekazanie zadania z kontekstem
- ✅ TTL pamięci — automatyczne wygasanie starych wspomnień
- ✅ Równoległa praca wielu agentów ze wspólną pamięcią (CRDT patterns)

---

## ❌ Czego ten projekt NIE rozwiązuje

- ❌ Implementacja konkretnego modelu LLM — to architektura/wzorce, nie model
- ❌ Bezpieczeństwo komunikacji między agentami — wymaga warstwy autoryzacji (`ishkarim-security`)
- ❌ Orkiestracja w czasie rzeczywistym — brak wbudowanego schedulera
- ❌ Wizualizacja grafu agentów w GUI

---

## ⚠️ Znane problemy i ograniczenia

- ⚠️ **Wzorce CRDT** są opisowe — brak gotowej produkcyjnej implementacji conflict-resolution
- ⚠️ **LangGraph checkpoint format** zmienia się między wersjami — migracje ręczne przy upgrade
- ⚠️ **Brak metryki 'zdrowia agenta'** — nie wiadomo kiedy agent jest 'zgubiony' bez zewnętrznego monitoringu
- ⚠️ **Handoff kontrakty** nie są walidowane schematem w runtime — łatwy błąd przy refactoringu

---

## 🎯 Przypadki użycia

- 🎯 Autonomiczny asystent badawczy działający przez wiele dni z pamięcią między sesjami
- 🎯 Pipeline przetwarzania dokumentów z checkpointami (resume po awarii serwera)
- 🎯 Multi-agent system do analizy kodu z podziałem ról (reviewer, fixer, tester)
- 🎯 Chatbot z długoterminową pamięcią preferencji użytkownika

---

## 📊 Matryca decyzyjna

| Pytanie | Odpowiedź |
|---------|-----------|
| Czy potrzebujesz GPU? | **NIE** — zaprojektowany dla CPU-only |
| Czy działa offline? | **TAK** — zero zewnętrznych zależności sieciowych |
| Czy jest produkcyjny? | **WZORCE** — referencja do implementacji, nie plug-and-play |
| Czy obsługuje skalowanie? | **LOKALNIE** — single-node, do ~kilku tysięcy dokumentów |
| Licencja? | **MIT** — możesz używać w projektach komercyjnych |

---

## 🔗 Powiązane projekty

Inne moduły Ishkarim które uzupełniają ten projekt:

| Projekt | Relacja |
|---------|---------|
| `ishkarim-rag` | Wyszukiwanie semantyczne nad bazą wiedzy |
| `ishkarim-sqlite` | Trwała pamięć i event-sourcing |
| `ishkarim-agent` | Architektura agentów AI |
| `ishkarim-security` | Bezpieczeństwo systemów AI |
| `ishkarim-bench` | Benchmarki wydajnościowe |

---

*Ostatnia aktualizacja: 2026-03-11 | Generator: `scripts/enrich_projects.py`*
