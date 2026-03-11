"""
ishkarim_agent — moduł z obszaru agent.

Architektury agentów AI: pamięć, checkpointy, handoff, ledger, pętle autonomiczne.

Źródła: 76 katalogów z repozytorium Ishkarim.
"""
from __future__ import annotations

__version__ = "0.1.0"
__area__ = "agent"



MODULES: list[str] = [
    '5minutowe-skanowanie-priorytetow',
    'AG2 i CrewAI\xa01.8.0\xa0– długowieczni agenci i pamięć',
    'AI in Games: 2025–26 Highlights',
    'Agent TODO atomowy: kontrolowana ekspansja z plików',
    'Agent TODO w PL: iteracyjny plan działania',
    'Agent TODO z dokumentów architektura i SPEC',
    'Agent zadań atomowych i iteracyjnych',
    'Agent‑memory Martian: fakty atomowe i nagrobki JSON',
    'Architektura trwałej pamięci agenta w SQLite',
    'Automatyczna pętla audytu governance',
    'Autonomiczne systemy CPU‑only',
    'Autonomiczne systemy i AGI lokalne',
    'Autonomiczny i samonaprawiający się DevOps',
    'Beads: pamięć agenta z git‑backed JSONL',
    'Bezpieczeństwo agentów AI w praktyce',
    'Brakujące ogniwo AI',
    'Checkpointy agentów LangGraph w czystym SQLite',
    'Claude Code ogranicza bloat kontekstu MCP',
    'Co to Molbot',
    'Cognitive Loop — sprzężenie zwrotne agentów równoległych',
    'CrewAI 1.8.1 — stabilne środowisko dla wielu agentów',
    'Designing a local multi‑session orchestrator',
    'Docling  - lokalny VLM-OCR do PDF (Feb 2026)',
    'Dwuczasowa pamięć agentów w SQLite',
    'Etapy pracy nierozdzielne',
    'Hierarchical Memory Models for Reflective Agents_02',
    'Hierarchiczna pamięć długoterminowa w HiMem',
    'Kafle pamięci roboczej dla trwałych agentów',
    'Kod systemu samoewoluującego',
    'Konsola agenta SQLite w CLI',
    'Kontrola TTL pamięci – praktyczny strażnik agentów',
    'Kontrowersje wokół matematyki agentów AI_02',
    'Kto zatwierdził tego agenta? Ryzyka dostępu i odpowiedzialności',
    'Ledger audytu dla pipeline’u agentów',
    'Linux jako proaktywny system z pętlą zdarzeń',
    'Lokalne modele mowy Mistral Voxtral',
    'MCP kontra CLI w produkcyjnych agentach',
    'Mapa monitoringu projektów: tydzień 2026‑W04',
    'Mapping AI Reasoning Over Time',
    'Memory Contracts Between Agents and Databases',
    'Mesa Sugarscape — lokalna symulacja agentów',
    'Minimalne pętle agentowe CPU: RWKV, Mamba, Phi-3 mini',
    'Minimalny ślad decyzyjny dla agentów',
    'Monitoring: lokalne AGI i systemy CPU‑first',
    'NVIDIA’s Guide to Sandboxing Agentic Workflows',
    'New experimental AI projects',
    'Niezawodna wymiana zadań między lokalnymi AI‑CLI',
    'Pamięć refleksyjna i wykrywanie błędów w agentach',
    'PocketFlow — mini‑framework pamięci lokalnej',
    'Projektowanie agentów z trwałą pamięcią semantyczną',
    'Projektowanie przekazywania zadań między agentami',
    'Pętle nadzoru dla systemów wieloagentowych',
    'Pętle poznawcze AGI na CPU',
    'Rdzeń Governance dla agentów autonomicznych',
    'Runtimy open source z wbudowanym mechanizmem handoff - checkpoint',
    'Ryzyka systemowe przy współdziałaniu agentów AI',
    'Równoległy Playground agentów',
    'Samonaprawiające się agenty w ekosystemie DevOps',
    'Seedowane benchmarki agentowe z lutego 2026',
    'Semantic diff‑and‑merge for agent tasks',
    'Stabilne kotwice sekcji w merge’u agentów',
    'Structured Agent Handoff via SQLite',
    'Szablony czatów i struktura',
    'Testy zapominania i halucynacji na poziomie operacji',
    'Trwała pamięć agentów w LangGraph z checkpointami',
    'Trwała pamięć i snapshoty w agentach',
    'Trwałość i planowanie życia agentów',
    'Tworzenie AGI na CPU',
    'Ulepszony prompt planowania',
    'VeritasGraph: lokalny GraphRAG z Neo4j',
    'Visualizing agent decisions through semantic graphs',
    'Warstwowa Pamięć dla Agentów',
    'World-models & game-agent benchmarks',
    'Wykorzystanie AI do analizy danych',
    'Wąskie gardło definicyjnych systemów AI',
    'Zadania modelu O3',
]


_REPO_ROOT: str | None = None


def _find_repo_root() -> str:
    """Auto-discover the Ishkarim repo root by walking up from __file__."""
    from pathlib import Path
    p = Path(__file__).resolve().parent
    for _ in range(10):
        if (p / "CATALOG.md").exists() or (p / "CHANGELOG.md").exists():
            return str(p)
        p = p.parent
    return str(Path(__file__).resolve().parents[5])  # fallback


def load_knowledge_index(root: str | None = None) -> list[dict]:
    """
    Zwraca listę rekordów ze wszystkich katalogów-źródeł obszaru.

    Args:
        root: ścieżka do katalogu głównego repozytorium (opcjonalne)

    Returns:
        Lista słowników z kluczami: name, doc_id, maturity, area
    """
    import re
    from pathlib import Path

    if root is None:
        root = _find_repo_root()

    results = []
    for name in MODULES:
        tags_path = Path(root) / name / "TAGS.md"
        if not tags_path.exists():
            continue
        tags = tags_path.read_text(errors="replace")
        doc_id = ""
        maturity = "draft"
        m = re.search(r"^doc_id:\s*(\S+)", tags, re.M)
        if m:
            doc_id = m.group(1)
        m2 = re.search(r"^maturity:\s*(\S+)", tags, re.M)
        if m2:
            maturity = m2.group(1)
        results.append({"name": name, "doc_id": doc_id, "maturity": maturity, "area": "agent"})
    return results


__all__ = ["MODULES", "load_knowledge_index", "__version__", "__area__"]
