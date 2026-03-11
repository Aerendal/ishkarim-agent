"""
extracted.py — fragmenty kodu z WORK.md dla obszaru agent.

UWAGA: To są fragmenty referencyjne wyekstrahowane z notatek badawczych.
Mogą wymagać dostosowania przed użyciem w produkcji.

Zawiera 14 fragmentów. Każdy poprzedzony komentarzem ze źródłem.
"""
# ruff: noqa
# type: ignore
from __future__ import annotations

# Source: Bezpieczeństwo agentów AI w praktyce
import json, hashlib, unicodedata, yaml

def canonicalize(obj):
    if isinstance(obj, dict):
        return {k: canonicalize(v) for k in sorted(obj)}
    if isinstance(obj, list):
        return [canonicalize(i) for i in obj]
    if isinstance(obj, str):
        return unicodedata.normalize('NFKC', obj)
    return obj

def config_hash(data: dict) -> str:
    canon = canonicalize(data)
    s = json.dumps(canon, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

# ────────────────────────────────────────────────────────────

# Source: Claude Code ogranicza bloat kontekstu MCP
budget = ContextBudget(total_tokens=6000)
decision = budget.can_add(tool_id, raw_json)
if decision.allowed:
    budget.commit(tool_id, raw_json)

# ────────────────────────────────────────────────────────────

# Source: Docling  - lokalny VLM-OCR do PDF (Feb 2026)
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, EasyOcrOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

pdf_opts = PdfPipelineOptions(artifacts_path="models/")
pdf_opts.do_ocr = True
pdf_opts.ocr_options = EasyOcrOptions(
    lang=["pl", "en"], download_enabled=False,
    force_full_page_ocr=False, bitmap_area_threshold=0.05)
conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_opts)})
result = conv.convert("input.pdf")
doc = result.document

# ────────────────────────────────────────────────────────────

# Source: Docling  - lokalny VLM-OCR do PDF (Feb 2026)
import json
def stable_json_dump(obj, path):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    Path(path).write_text(data + "\n", encoding="utf-8")

# ────────────────────────────────────────────────────────────

# Source: Docling  - lokalny VLM-OCR do PDF (Feb 2026)
# Klucz: prov.page_no + traversal drzewa children (#/body → preorder)
def item_pages(item): return sorted({p["page_no"] for p in item.get("prov",[]) if "page_no" in p})
def split_textitem_by_prov(item): # rozcięcie wg prov.charspan
    txt = item.get("text", "")
    for p in item.get("prov", []):
        start, end = p["charspan"]
        yield PageSpan(page_no=p["page_no"], text=txt[start:end], bbox=p["bbox"])

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
import numpy as np

def build_landscape(
    width: int, height: int, max_cap: int,
    peak_sugar: tuple[int,int], peak_spice: tuple[int,int]
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Zwraca (sugar, spice, max_sugar, max_spice) jako tablice int16."""
    xs = np.arange(width)[None, :]
    ys = np.arange(height)[:, None]
    dist_s = np.abs(xs - peak_sugar[0]) + np.abs(ys - peak_sugar[1])
    dist_p = np.abs(xs - peak_spice[0]) + np.abs(ys - peak_spice[1])
    max_sugar = np.clip(max_cap - dist_s, 0, max_cap).astype(np.int16)
    max_spice = np.clip(max_cap - dist_p, 0, max_cap).astype(np.int16)
    return max_sugar.copy(), max_spice.copy(), max_sugar, max_spice

def growback(sugar, spice, max_sugar, max_spice):
    """In-place growback: +1 do maksimum."""
    np.minimum(max_sugar, sugar + 1, out=sugar)
    np.minimum(max_spice, spice + 1, out=spice)

def assert_world_invariants(sugar, spice, max_sugar, max_spice):
    if (sugar < 0).any() or (spice < 0).any():
        raise ValueError("Negative resource detected")
    if (sugar > max_sugar).any() or (spice > max_spice).any():
        raise ValueError("Resource exceeds max capacity")

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
import math
EPS = 1e-12

def mrs(sugar: float, spice: float, m_sugar: float, m_spice: float) -> float:
    sugar, spice = max(sugar, 0.0), max(spice, 0.0)
    if sugar <= EPS: return math.inf
    if spice <= EPS: return 0.0
    return (spice * m_sugar) / (sugar * m_spice)

def trade_pair(a, b, max_iters: int = 64) -> int:
    """Zwraca liczbę wykonanych transakcji. Suma zasobów każdego dobra jest zachowana."""
    trades = 0
    for _ in range(max_iters):
        mrs_a = mrs(a.sugar, a.spice, a.metabolism_sugar, a.metabolism_spice)
        mrs_b = mrs(b.sugar, b.spice, b.metabolism_sugar, b.metabolism_spice)
        if mrs_a == mrs_b or (math.isinf(mrs_a) and math.isinf(mrs_b)):
            break
        high, low = (a, b) if mrs_a > mrs_b else (b, a)
        m_h = mrs(high.sugar, high.spice, high.metabolism_sugar, high.metabolism_spice)
        m_l = mrs(low.sugar,  low.spice,  low.metabolism_sugar,  low.metabolism_spice)
        p = math.sqrt(m_h * m_l) if not (math.isinf(m_h) or math.isinf(m_l)) else math.inf
        if p <= 0 or math.isnan(p): break
        ds = 1.0 if p > 1.0 else 1.0/p   # cukier od low do high
        dp = p if p > 1.0 else 1.0        # przyprawa od high do low
        # Walidacja dostępności i no-cross-over
        if high.sugar + ds < 0 or high.spice - dp < 0: break
        if low.sugar - ds < 0 or low.spice + dp < 0:   break
        m_h2 = mrs(high.sugar + ds, high.spice - dp, high.metabolism_sugar, high.metabolism_spice)
        m_l2 = mrs(low.sugar  - ds, low.spice  + dp, low.metabolism_sugar,  low.metabolism_spice)
        if m_h2 < m_l2: break  # cross-over
        high.sugar += ds;  high.spice -= dp
        low.sugar  -= ds;  low.spice  += dp
        trades += 1
        if abs(m_h2 - m_l2) < EPS: break
    return trades

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
def compute_gini(values: list) -> float:
    arr = sorted(v for v in values if v is not None and v >= 0)
    n = len(arr)
    if n == 0 or sum(arr) == 0: return 0.0
    cum = sum(i * v for i, v in enumerate(arr, 1))
    total = sum(arr)
    return (2 * cum) / (n * total) - (n + 1) / n

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
import json, hashlib, os, tempfile

def config_hash(config: dict) -> str:
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()[:8]

def atomic_to_csv(df, path: str):
    dir_ = os.path.dirname(path) or "."
    with tempfile.NamedTemporaryFile(mode="w", dir=dir_, delete=False, suffix=".tmp") as tmp:
        df.to_csv(tmp.name, index=True)
        tmp.flush(); os.fsync(tmp.fileno())
    os.replace(tmp.name, path)

def write_manifest(path: str, data: dict):
    """Atomowy zapis manifest.json."""
    atomic_to_csv.__wrapped__ if False else None
    dir_ = os.path.dirname(path) or "."
    with tempfile.NamedTemporaryFile(mode="w", dir=dir_, delete=False, suffix=".tmp") as tmp:
        json.dump(data, tmp, indent=2, default=str)
        tmp.flush(); os.fsync(tmp.fileno())
    os.replace(tmp.name, path)

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
# Kontrakt CLI:
# python -m sugarscape.runner \
#   --steps 500 --seed 42 \
#   --out runs/sugarscape_g1mt \
#   --collect-every 1 \
#   --snapshot-every 25

import itertools
from multiprocessing import Pool
import os

def param_grid(grid_dict: dict):
    keys = sorted(grid_dict.keys())
    for combo in itertools.product(*[grid_dict[k] for k in keys]):
        yield dict(zip(keys, combo))

def run_task(task: dict):
    os.environ.update({"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1",
                       "OPENBLAS_NUM_THREADS":"1","PYTHONHASHSEED":"0"})
    return run_single_experiment(task)

def run_batch(configs: list, seeds: list, out_dir: str, n_workers: int = 4):
    tasks = [{"config": c, "seed": s, "out_dir": out_dir}
             for c in sorted(configs, key=str) for s in sorted(seeds)]
    with Pool(processes=n_workers) as pool:
        pool.map(run_task, tasks)

# ────────────────────────────────────────────────────────────

# Source: Projektowanie przekazywania zadań między agentami
def jcs_serialize(obj: Any) -> bytes:
    """RFC8785-like: sort keys recursively, no whitespace, proper number serialization."""
    if isinstance(obj, dict):
        items = sorted(obj.items(), key=lambda x: x[0])
        parts = [jcs_serialize(k) + b":" + jcs_serialize(v) for k, v in items]
        return b"{" + b",".join(parts) + b"}"
    elif isinstance(obj, list):
        return b"[" + b",".join(jcs_serialize(x) for x in obj) + b"]"
    elif isinstance(obj, bool):
        return b"true" if obj else b"false"
    elif obj is None:
        return b"null"
    elif isinstance(obj, int):
        return str(obj).encode()
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            raise ValueError(f"Invalid float: {obj}")
        # strip trailing .0 for integers
        if obj == int(obj) and not math.isinf(obj):
            return str(int(obj)).encode()
        return repr(obj).encode()
    elif isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False).encode()
    raise TypeError(f"Unserializable type: {type(obj)}")

# ────────────────────────────────────────────────────────────

# Source: Projektowanie przekazywania zadań między agentami
# test_hash_jcs.py
def test_stable_hash():
    env = {"z": 1, "a": 2, "b": {"y": 3, "x": 4}}
    h1 = content_hash(env)
    h2 = content_hash({"a": 2, "b": {"x": 4, "y": 3}, "z": 1})
    assert h1 == h2, "Hash musi być niezależny od kolejności kluczy"

def test_mutated_changes_hash():
    env = {"a": 1}
    h1 = content_hash(env)
    env["a"] = 2
    h2 = content_hash(env)
    assert h1 != h2

# test_dag.py
def test_no_cycles():
    actions = [
        {"id": "A", "depends_on": []},
        {"id": "B", "depends_on": ["A"]},
        {"id": "C", "depends_on": ["A", "B"]},
    ]
    assert validate_dag(actions) == []  # brak błędów

def test_cycle_detected():
    actions = [
        {"id": "A", "depends_on": ["C"]},
        {"id": "B", "depends_on": ["A"]},
        {"id": "C", "depends_on": ["B"]},
    ]
    errors = validate_dag(actions)
    assert any("cycle" in e.lower() for e in errors)

# ────────────────────────────────────────────────────────────

# Source: VeritasGraph: lokalny GraphRAG z Neo4j
from veritasgraph import VisionRAGConfig, Pipeline
config = VisionRAGConfig(ingest_mode="document-centric")
pipeline = Pipeline(config)
pipeline.ingest_pdf("document.pdf")

# ────────────────────────────────────────────────────────────

# Source: VeritasGraph: lokalny GraphRAG z Neo4j
import json, time, uuid, requests
from pathlib import Path

API_URL = "http://127.0.0.1:7860/api/query"

def post_query(payload):
    r = requests.post(API_URL, json=payload, timeout=600)
    r.raise_for_status()
    return r.json()

for case in load_cases("harness/datasets/cases.jsonl"):
    resp = post_query({"query_text": case["query"], "filters": case.get("scope",{})})
    claims = resp.get("claims", [])
    covered = [c for c in claims if c.get("evidence")]
    claim_coverage = len(covered) / len(claims) if claims else 0.0
    assert claim_coverage >= case["expected"]["min_claim_coverage"]
