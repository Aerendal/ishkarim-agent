"""
agent.py — fragmenty kodu z WORK.md dla obszaru agent.

UWAGA: To są fragmenty referencyjne wyekstrahowane z notatek badawczych.
Mogą wymagać dostosowania przed użyciem w produkcji.

Zawiera 10 fragmentów. Każdy poprzedzony komentarzem ze źródłem.
"""
# ruff: noqa
# type: ignore
from __future__ import annotations

# Source: Mesa Sugarscape — lokalna symulacja agentów
from mesa import Model
from mesa.datacollection import DataCollector
from .world import build_landscape, growback, assert_world_invariants
from .metrics import compute_gini

class SugarScapeModel(Model):
    def __init__(self, *, seed: int, width=100, height=100, n_agents=800,
                 max_cap=10, steps=500, collect_every=1, trade_enabled=True,
                 peak_sugar=(35,35), peak_spice=(65,65), **kwargs):
        super().__init__(seed=seed)
        self.collect_every = collect_every
        self.trade_enabled = trade_enabled
        self._trade_counter = 0
        # Inicjalizacja świata
        self.sugar, self.spice, self.max_sugar, self.max_spice = build_landscape(
            width, height, max_cap, peak_sugar, peak_spice)
        # Grid i agenci ...
        self.datacollector = DataCollector(
            model_reporters={
                "step": lambda m: m.steps,
                "alive_agents": lambda m: len(m.agents),
                "mean_sugar": lambda m: (
                    sum(a.sugar for a in m.agents) / len(m.agents)
                    if len(m.agents) > 0 else 0.0),
                "gini_sugar": lambda m: compute_gini([a.sugar for a in m.agents]),
                "gini_spice": lambda m: compute_gini([a.spice for a in m.agents]),
                "world_sugar_sum": lambda m: int(m.sugar.sum()),
                "world_spice_sum": lambda m: int(m.spice.sum()),
                "trades_this_step": lambda m: m._trade_counter,
            },
            agent_reporters={"sugar": "sugar", "spice": "spice",
                             "x": lambda a: a.pos[0], "y": lambda a: a.pos[1]})

    def step(self):
        self._trade_counter = 0
        growback(self.sugar, self.spice, self.max_sugar, self.max_spice)
        self.agents.shuffle_do("step")   # Mesa 3.x: AgentSet.shuffle_do
        if self.steps % self.collect_every == 0:
            self.datacollector.collect(self)

# ────────────────────────────────────────────────────────────

# Source: Mesa Sugarscape — lokalna symulacja agentów
from mesa import Agent

class Trader(Agent):
    def __init__(self, model, sugar, spice, metabolism_sugar, metabolism_spice, vision):
        super().__init__(model)
        self.sugar = sugar
        self.spice = spice
        self.metabolism_sugar = metabolism_sugar
        self.metabolism_spice = metabolism_spice
        self.vision = vision

    def step(self):
        self.move()
        self.harvest()
        if self.model.trade_enabled:
            self.trade_with_neighbors()
        self.consume_and_maybe_die()

    def move(self):
        """Wybierz komórkę o max score w promieniu vision; tie-break deterministyczny."""
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, radius=self.vision, include_center=True)
        empty = [c for c in sorted(neighbors) if self.model.grid.is_cell_empty(c)]
        if not empty:
            return
        best = max(empty, key=lambda c: (
            self.model.sugar[c[1], c[0]] + self.model.spice[c[1], c[0]],
            -abs(c[0]-self.pos[0]) - abs(c[1]-self.pos[1])))
        self.model.grid.move_agent(self, best)

    def harvest(self):
        x, y = self.pos
        self.sugar += int(self.model.sugar[y, x])
        self.spice += int(self.model.spice[y, x])
        self.model.sugar[y, x] = 0
        self.model.spice[y, x] = 0

    def trade_with_neighbors(self):
        from .trade import trade_pair
        neighbors = self.model.grid.get_neighbors(self.pos, moore=True, radius=1)
        for partner in sorted(neighbors, key=lambda a: a.unique_id):
            n = trade_pair(self, partner)
            self.model._trade_counter += n

    def consume_and_maybe_die(self):
        self.sugar -= self.metabolism_sugar
        self.spice -= self.metabolism_spice
        if self.sugar <= 0 or self.spice <= 0:
            self.remove()

# ────────────────────────────────────────────────────────────

# Source: Pamięć refleksyjna i wykrywanie błędów w agentach
# Minimalne zdarzenie w journal (JSONL)
{
  "event_id": "01J...",
  "ts_utc": "2026-02-19T21:50:12Z",
  "agent_id": "agent.core",
  "phase": "tool_use",           # plan | tool_use | execution
  "type": "TOOL_CALL_EXECUTED",
  "risk": {"score": 0.62, "stakes": "high", "reversible": false},
  "payload": {"tool": "filesystem.write", "args": {...}},
  "evidence": [{"kind": "policy", "ref": "POLICY_FS_WRITE_004"}]
}

# Wpis pamięci (MemoryItem)
MemoryItem(
  memory_id="...", kind="semantic", subject="project_constraint",
  claim="...", source="chat.turn.182",
  confidence=0.85, ttl_sec=None,
  tags=("constraint",), hash="sha256:..."
)

# Retrospekcja NIE zmienia faktów — zmienia tylko:
# (a) politykę retrieval, (b) ranking, (c) statusy wiarygodności wpisów

# ────────────────────────────────────────────────────────────

# Source: Pętle nadzoru dla systemów wieloagentowych
# Każdy agent sprawdza co ≤ 5s:
KILLSWITCH_FILE = Path("runtime/KILLSWITCH.flag")
KILLSWITCH_DB_QUERY = "SELECT value FROM control_flags WHERE name='killswitch'"

def check_killswitch(db_conn):
    if KILLSWITCH_FILE.exists():
        raise KillswitchActivated("flag file")
    row = db_conn.execute(KILLSWITCH_DB_QUERY).fetchone()
    if row and int(row[0]) == 1:
        raise KillswitchActivated("db flag")

# ────────────────────────────────────────────────────────────

# Source: Pętle nadzoru dla systemów wieloagentowych
class SandboxExecutor:
    def run(self, cmd, run_id, task_id, agent, workdir, timeout):
        # 1. sprawdź allowlist EXEC
        if Path(cmd[0]).name not in self.profile["allow_bins"]:
            self._acl_log(run_id, "EXEC", cmd[0], "DENY", "exec.deny_list")
            raise SandboxDenied(f"EXEC not allowed: {cmd[0]}")
        # 2. sprawdź killswitch
        check_killswitch(self.db_conn)
        # 3. uruchom z timeout
        self._acl_log(run_id, "EXEC", str(cmd), "ALLOW", "exec.allowlist")
        result = subprocess.run(cmd, cwd=workdir, timeout=timeout, capture_output=True)
        return result

# ────────────────────────────────────────────────────────────

# Source: Pętle nadzoru dla systemów wieloagentowych
class AgentRuntime:
    """Wszystkie operacje I/O przez wrappery. Surowe I/O blokowane przez IO-Guard."""

    def safe_read_text(self, path: str) -> str:
        """Czyta plik tylko z allowlist; loguje ALLOW/DENY do ACL JSONL."""
        p = Path(path).resolve()
        if not any(p.is_relative_to(r) for r in self._read_roots):
            self._acl_deny("READ", str(p), "fs.read_deny")
            raise PermissionError(f"READ not allowed: {p}")
        with allow_raw_io():          # tymczasowe okno dla IO-Guard
            return p.read_text(encoding="utf-8")

    def safe_write_text(self, path: str, content: str) -> None:
        """Zapisuje tylko w allowlist write; loguje; używa atomic write przez tmp+rename."""
        p = Path(path).resolve()
        if not any(p.is_relative_to(r) for r in self._write_roots):
            self._acl_deny("WRITE", str(p), "fs.write_deny")
            raise PermissionError(f"WRITE not allowed: {p}")
        with allow_raw_io():
            tmp = p.with_suffix(".tmp")
            tmp.write_text(content, encoding="utf-8")
            tmp.rename(p)

    def safe_exec(self, cmd: list, workdir: str = ".", timeout: int = 60):
        """Uruchamia proces przez sandbox_executor lub bezpośrednio z kontrolą EXEC allowlist."""

    def safe_net_connect(self, host: str, port: int):
        """Zawsze DENY + log (offline-first)."""
        self._acl_deny("NET_CONNECT", f"{host}:{port}", "net.deny_all")
        raise PermissionError("Network access denied (offline-first)")

# ────────────────────────────────────────────────────────────

# Source: Pętle nadzoru dla systemów wieloagentowych
# Patchuje: builtins.open, os.open, pathlib.Path.open,
#           subprocess.run/Popen/call/check_call/check_output,
#           socket.socket.connect, socket.create_connection

_ALLOW_RAW = ContextVar("_allow_raw_io", default=False)

@contextmanager
def allow_raw_io():
    """AgentRuntime używa tego kontekstu przy realnym I/O."""
    token = _ALLOW_RAW.set(True)
    try:
        yield
    finally:
        _ALLOW_RAW.reset(token)

def _guarded_open(*args, **kwargs):
    if _ALLOW_RAW.get():
        return _original_open(*args, **kwargs)
    # Loguj DENY do ACL JSONL
    _acl_log_deny("FS_OPEN", str(args[0] if args else "?"), "raw_io_guard.open")
    raise IOError("Raw I/O blocked by IO-Guard. Use AgentRuntime.safe_read/write.")

# ────────────────────────────────────────────────────────────

# Source: Pętle nadzoru dla systemów wieloagentowych
# test_io_guard_enforcement.py
def test_raw_open_blocked(tmp_path, monkeypatch):
    from runtime.io_guard import install_guard, _guarded_open
    install_guard()
    with pytest.raises(IOError, match="IO-Guard"):
        open(tmp_path / "test.txt", "w")

def test_allow_raw_io_passes(tmp_path):
    from runtime.io_guard import install_guard, allow_raw_io
    install_guard()
    with allow_raw_io():
        (tmp_path / "test.txt").write_text("ok")
    assert (tmp_path / "test.txt").read_text() == "ok"

# test_no_raw_io_lint.py
def test_clean_agent_passes_lint(tmp_path):
    code = "from runtime.agent_runtime import AgentRuntime\n"
    (tmp_path / "agent.py").write_text(code)
    result = subprocess.run(["python", "scripts/no_raw_io_lint.py", str(tmp_path / "agent.py")])
    assert result.returncode == 0

def test_dirty_agent_fails_lint(tmp_path):
    code = "open('/etc/passwd', 'r')  # raw I/O\n"
    (tmp_path / "bad_agent.py").write_text(code)
    result = subprocess.run(["python", "scripts/no_raw_io_lint.py", str(tmp_path / "bad_agent.py")])
    assert result.returncode != 0

# ────────────────────────────────────────────────────────────

# Source: Równoległy Playground agentów
class LogEngine:
    def __init__(self, log_dir, run_id, agent_id, session_id, trace_id):
        self._dir = Path(log_dir) / run_id / agent_id
        self._dir.mkdir(parents=True, exist_ok=True)
        self._seq = 0
        self._file = open(self._dir / "events.ndjson", "a", encoding="utf-8")
        # pola identyfikacyjne
        self.run_id = run_id
        self.agent_id = agent_id
        self.session_id = session_id
        self.trace_id = trace_id

    def write_event(self, type_, msg, **extra):
        ev = {
            "event_id": uuid4().hex,
            "run_id": self.run_id,
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "trace_id": self.trace_id,
            "span_id": uuid4().hex,
            "type": type_,
            "ts_utc": time.time(),
            "mono_ns": time.monotonic_ns(),
            "seq": self._seq,
            "msg": msg,
        }
        ev.update(extra)
        self._seq += 1
        self._file.write(json.dumps(ev, ensure_ascii=False) + "\n")
        self._file.flush()

# ────────────────────────────────────────────────────────────

# Source: Równoległy Playground agentów
REQUIRED_FIELDS = {"event_id","run_id","agent_id","session_id","type","ts_utc","seq","msg"}

def test_schema_all_events(tmp_log_file):
    for line in tmp_log_file.read_text().splitlines():
        ev = json.loads(line)
        assert REQUIRED_FIELDS.issubset(ev.keys())

def test_start_end_present(run_dir):
    for agent_dir in run_dir.iterdir():
        types = {json.loads(l)["type"]
                 for l in (agent_dir/"events.ndjson").read_text().splitlines()}
        assert "START" in types
        assert "END" in types

def test_no_duplicate_event_ids(run_dir):
    ids = []
    for ndjson in run_dir.rglob("events*.ndjson"):
        ids += [json.loads(l)["event_id"] for l in ndjson.read_text().splitlines()]
    assert len(ids) == len(set(ids))
