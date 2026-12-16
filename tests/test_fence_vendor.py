"""CLAUDE.md rule 1 / Stage 2d A1.3 — the vendor fence, asserted statically.

`vendor/` may import `rangeengine/`. Nothing in `rangeengine/` may import `vendor/` or `extract/`, or read
`data/out/` or `data/pdfs/`. The direction of the import IS the fence: it is what keeps vendor material out
of the engine and out of anything the engine persists.

Static on purpose: importing the modules to find out would run them, and a test that has to run engine code
to prove the engine does not touch vendor data proves less than reading the source does.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ENGINE = REPO / "rangeengine"
FORBIDDEN_MODULES = ("vendor", "extract")
FORBIDDEN_PATHS = ("data/out", "data/pdfs")


SELF = Path(__file__).resolve()


def _sources():
    """Every rangeengine source except this file: the fence test has to name what it forbids, and it is the
    only file under rangeengine/ allowed to. Nothing else is exempt, tests included."""
    return sorted(f for f in ENGINE.rglob("*.py") if f.resolve() != SELF)


def _imports(tree: ast.AST) -> set[str]:
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(n.name.split(".")[0] for n in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module.split(".")[0])
    return mods


def _docstrings(tree: ast.AST) -> set[int]:
    """id() of every node that is a module/class/function docstring — prose, not a path the code opens."""
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                out.add(id(body[0].value))
    return out


def test_rangeengine_never_imports_vendor_or_extract():
    offenders = {}
    for f in _sources():
        bad = _imports(ast.parse(f.read_text(), filename=str(f))) & set(FORBIDDEN_MODULES)
        if bad:
            offenders[str(f.relative_to(REPO))] = sorted(bad)
    assert not offenders, f"rangeengine/ must not import {FORBIDDEN_MODULES}: {offenders}"


def test_rangeengine_never_names_a_vendor_data_path_in_code():
    """A string literal is how a path gets opened. Docstrings are exempt — stage2f's docstring has to be able
    to say WHY it does not read data/out/ — but any other literal naming one is a breach."""
    offenders = {}
    for f in _sources():
        tree = ast.parse(f.read_text(), filename=str(f))
        doc = _docstrings(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc:
                hit = [p for p in FORBIDDEN_PATHS if p in node.value]
                if hit:
                    offenders.setdefault(str(f.relative_to(REPO)), []).append((node.lineno, hit))
    assert not offenders, f"rangeengine/ must not name a vendor data path in code: {offenders}"


def test_the_fence_test_would_catch_a_breach(tmp_path):
    """The assertions above pass trivially if the scan is broken, so scan a planted breach and require hits."""
    bad = tmp_path / "breach.py"
    bad.write_text("import vendor\nPATH = 'data/out/vendor_levels.csv'\n")
    tree = ast.parse(bad.read_text())
    assert _imports(tree) & set(FORBIDDEN_MODULES) == {"vendor"}
    literals = [n.value for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in _docstrings(tree)]
    assert any("data/out" in s for s in literals)


def test_vendor_may_import_rangeengine():
    """The allowed direction. vendor/ is research code outside the engine; it reads data/out/ and imports the
    harness, never the reverse (A1.3)."""
    pytest.importorskip("pandas")
    import vendor.levels as vl
    assert vl.UNIVERSE == ("BTC", "ETH", "SOL", "AVAX")
    assert "rangeengine" not in _imports(ast.parse((REPO / "vendor" / "levels.py").read_text()))
