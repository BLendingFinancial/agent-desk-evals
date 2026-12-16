"""Stage E1 pre-registration item 2, as amended by E1-a2 (7 Oct 2026) and built for E1-b live (10 Oct 2026, playbook
v2.3): the write-endpoint call-site scan, and the EXEC_LIVE guard.

Scans every non-test .py under agent/, journal/, scripts/ and rangeengine/ (read only) with the AST. Flagged:
  - a string literal used as a request path: `/0/private/AddOrder|EditOrder|CancelOrder|AmendOrder`
  - attribute access `.AddOrder`, `.EditOrder`, `.CancelOrder`, `.AmendOrder`
  - the exec key's Keychain names `KRAKEN_EXEC_KEY`, `KRAKEN_EXEC_SECRET`
Docstrings, comments and test names are exempt (item 2). Write-path sites are permitted in agent/executor.py only, in
`submit_validate` (validate=true on every request) and in `_send_live`, whose first statement asserts
`exec_live() is True`. The exec key's names appear only in `_exec_transport`. Bare endpoint names as payload labels
are allowed in agent/executor.py only. EXEC_LIVE is defined once in agent/config.py as False (committed), read once
in agent.executor.exec_live, and never set by environment, flag or argument."""
from __future__ import annotations

import ast
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NAMES = ("AddOrder", "EditOrder", "CancelOrder", "AmendOrder")
PATH_RE = re.compile(r"/0/private/(" + "|".join(NAMES) + r")\b")
BARE_RE = re.compile(r"\b(" + "|".join(NAMES) + r")\b")
EXECUTOR = REPO / "agent" / "executor.py"
KEY_NAMES = ("KRAKEN_EXEC_KEY", "KRAKEN_EXEC_SECRET")
PERMITTED = "submit_validate"
LIVE_SENDER = "_send_live"
KEY_READER = "_exec_transport"     # 10 Oct 2026: reads the exec key for submit_validate and key_info (GetApiKeyInfo)


def _docstring_nodes(tree) -> set[int]:
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            first = n.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
                    and isinstance(first.value.value, str):
                out.add(id(first.value))
    return out


def _guarded(fn: ast.FunctionDef) -> bool:
    """First statement (after the docstring) is `assert exec_live() is True`."""
    body = [s for s in fn.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
    if not body or not isinstance(body[0], ast.Assert):
        return False
    t = body[0].test
    return (isinstance(t, ast.Compare) and isinstance(t.left, ast.Call) and isinstance(t.left.func, ast.Name)
            and t.left.func.id == "exec_live" and isinstance(t.ops[0], ast.Is)
            and isinstance(t.comparators[0], ast.Constant) and t.comparators[0].value is True)


def _sites(path: Path) -> list[tuple[str, int, str, str | None]]:
    """(kind, line, text, enclosing function) for every flagged node."""
    tree = ast.parse(path.read_text())
    docs = _docstring_nodes(tree)
    parent_fn: dict[int, ast.FunctionDef] = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                parent_fn.setdefault(id(n), fn)
    out = []
    for n in ast.walk(tree):
        fn = parent_fn.get(id(n))
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs:
            if PATH_RE.search(n.value):
                out.append(("path", n.lineno, n.value, fn))
            elif any(k in n.value for k in KEY_NAMES):
                out.append(("key", n.lineno, n.value, fn))
            elif BARE_RE.search(n.value):
                out.append(("bare", n.lineno, n.value, fn))
        elif isinstance(n, ast.Attribute) and n.attr in NAMES:
            out.append(("attr", n.lineno, n.attr, fn))
    return out


def _production_files():
    for d in ("agent", "journal", "scripts", "rangeengine"):
        for p in (REPO / d).rglob("*.py"):
            if "/tests/" not in str(p) and ".venv" not in p.parts:
                yield p


def test_no_write_call_site_or_exec_key_outside_submit_validate():
    bad = []
    for p in _production_files():
        for kind, line, text, fn in _sites(p):
            rel = p.relative_to(REPO)
            if p == EXECUTOR and kind == "bare":
                continue                                     # payload labels, executor only
            if p == EXECUTOR and kind == "path" and fn is not None and (
                    fn.name == PERMITTED or (fn.name == LIVE_SENDER and _guarded(fn))):
                continue
            if p == EXECUTOR and kind == "key" and fn is not None and fn.name == KEY_READER:
                continue
            bad.append(f"{rel}:{line} {kind} {text!r} in {fn.name if fn else '(module)'}")
    assert bad == []


def test_submit_validate_is_the_only_site_sets_validate_true_and_only_the_executor_calls_it():
    sites = {(k, fn.name if fn else None) for k, _l, _t, fn in _sites(EXECUTOR) if k in ("path", "key")}
    assert sites == {("path", PERMITTED), ("path", LIVE_SENDER), ("key", KEY_READER)}
    ex = ast.parse(EXECUTOR.read_text())
    callers = {f.name for f in ast.walk(ex) if isinstance(f, ast.FunctionDef)
               for n in ast.walk(f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
               and n.func.id == KEY_READER}
    assert callers == {PERMITTED, "key_info", LIVE_SENDER}     # the key reader is used by these three only
    sender = next(f for f in ast.walk(ex) if isinstance(f, ast.FunctionDef) and f.name == LIVE_SENDER)
    assert _guarded(sender), "_send_live must first assert exec_live() is True"
    tree = ast.parse(EXECUTOR.read_text())
    fn = next(f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == PERMITTED)
    sets = [n for n in ast.walk(fn) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript)
            and isinstance(n.targets[0].slice, ast.Constant) and n.targets[0].slice.value == "validate"]
    assert len(sets) == 1 and isinstance(sets[0].value, ast.Constant) and sets[0].value.value == "true"
    asserts = [n for n in ast.walk(fn) if isinstance(n, ast.Assert)]
    assert asserts and "validate" in ast.unparse(asserts[0].test)
    for p in _production_files():
        if p == EXECUTOR:
            continue
        calls = [n for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.Call)
                 and ((isinstance(n.func, ast.Name) and n.func.id == PERMITTED)
                      or (isinstance(n.func, ast.Attribute) and n.func.attr == PERMITTED))]
        assert calls == [], f"{p.relative_to(REPO)} calls {PERMITTED}"
        live = [n for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.Call)
                and ((isinstance(n.func, ast.Name) and n.func.id == LIVE_SENDER)
                     or (isinstance(n.func, ast.Attribute) and n.func.attr == LIVE_SENDER))]
        assert live == [], f"{p.relative_to(REPO)} calls {LIVE_SENDER}"


CONFIG = REPO / "agent" / "config.py"


def _assigns_exec_live(tree) -> list:
    out = []
    for n in ast.walk(tree):
        targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, (ast.AnnAssign,
                                                                                          ast.AugAssign)) else []
        for tg in targets:
            if (isinstance(tg, ast.Name) and tg.id == "EXEC_LIVE") or \
                    (isinstance(tg, ast.Attribute) and tg.attr == "EXEC_LIVE"):
                out.append(n)
    return out


def test_exec_live_is_false_in_the_committed_config():
    """Defined once, as the constant False, in agent/config.py — in the working tree and at HEAD."""
    import re
    import subprocess
    [a] = _assigns_exec_live(ast.parse(CONFIG.read_text()))
    assert isinstance(a.value, ast.Constant) and a.value.value is False
    head = subprocess.run(["git", "show", "HEAD:agent/config.py"], cwd=REPO, capture_output=True, text=True)
    if head.returncode == 0:
        assert re.findall(r"^EXEC_LIVE\s*=.*$", head.stdout, re.M) == ["EXEC_LIVE = False"]


def test_exec_live_is_read_in_one_place_and_never_set_by_env_flag_or_argument():
    reads, sets, env, flags, consts = [], [], [], [], []
    for p in _production_files():
        tree = ast.parse(p.read_text())
        docs = _docstring_nodes(tree)
        rel = str(p.relative_to(REPO))
        parent_fn = {}
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(fn):
                    parent_fn.setdefault(id(n), fn.name)
        assigned = {id(x) for a in _assigns_exec_live(tree) for x in ast.walk(a)}
        if p != CONFIG:
            sets += [f"{rel}:{a.lineno}" for a in _assigns_exec_live(tree)]
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr == "EXEC_LIVE" and id(n) not in assigned:
                reads.append((rel, parent_fn.get(id(n))))
            if isinstance(n, ast.Name) and n.id == "EXEC_LIVE" and id(n) not in assigned:
                reads.append((rel, parent_fn.get(id(n))))
            if isinstance(n, ast.Call):
                src = ast.unparse(n.func)
                args = " ".join(ast.unparse(a) for a in n.args)
                if src in ("setattr", "getattr") and "EXEC_LIVE" in args:
                    sets.append(f"{rel}:{n.lineno} {src}")
                if ("environ" in src or "getenv" in src) and "LIVE" in args.upper():
                    env.append(f"{rel}:{n.lineno}")
                if src.endswith("add_argument") and "live" in args.lower():
                    flags.append(f"{rel}:{n.lineno} {args}")
            if isinstance(n, ast.Subscript) and "environ" in ast.unparse(n.value) and \
                    "LIVE" in ast.unparse(n.slice).upper():
                env.append(f"{rel}:{n.lineno}")
            if isinstance(n, ast.Constant) and n.value == "EXEC_LIVE" and id(n) not in docs:
                consts.append(f"{rel}:{n.lineno}")
    assert reads == [("agent/executor.py", "exec_live")], reads
    assert sets == [] and env == [] and flags == [] and consts == [], (sets, env, flags, consts)
    for sh in list((REPO / "scripts").rglob("*.sh")) + list((REPO / "scripts").rglob("*.plist")):
        assert "EXEC_LIVE" not in sh.read_text(), sh


def test_the_scan_catches_what_it_should(tmp_path):
    """The scanner itself: a request path in an unguarded function, an attribute, and a guarded one."""
    src = tmp_path / "m.py"
    src.write_text('"""AddOrder in a docstring is exempt."""\n'
                   'EXEC_LIVE = False\n'
                   'def bad():\n    return "/0/private/CancelOrder"\n'
                   'def worse(k):\n    return k.AddOrder\n'
                   'def ok():\n    assert exec_live() is True\n    return "/0/private/AddOrder"\n'
                   'def key():\n    return "KRAKEN_EXEC_SECRET"\n')
    sites = _sites(src)
    kinds = {(k, fn.name if fn else None) for k, _l, _t, fn in sites}
    assert kinds == {("path", "bad"), ("attr", "worse"), ("path", "ok"), ("key", "key")}
    tree = ast.parse(src.read_text())
    fns = {f.name: f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)}
    assert _guarded(fns["ok"]) and not _guarded(fns["bad"])
