"""Task 6 (14 Oct 2026): the draft prompt is one file under agent/prompts/, and every brief prints its SHA-256."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from agent import brief, drafts

REPO = Path(__file__).resolve().parents[2]
PROMPT = REPO / "agent" / "prompts" / "drafts.md"
DAY = "2026-10-14"
# audit R27: the literal SHA-256 of the v2.1e prompt, as every brief since 15 Oct prints it. A change to the prompt
# fails this test until the literal is updated by a commit that says why (v2.1e: the prompt is unchanged).
PROMPT_SHA256 = "bb6130e03b7275877b933543849542171964811c78e0438fccf870abdb664b07"
HEADER = ["run_at_utc", "decision_day", "asset", "band_config", "mark", "mark_bar_open_utc", "data_age_h",
          "sigma_1d_realized", "sigma_1d_blended", "sigma_1d_band", "sigma_1d", "trend", "k", "buy", "sell",
          "half_width_pct", "usdcad"]


def test_one_prompt_file_and_drafts_reads_it():
    assert sorted(p.name for p in PROMPT.parent.iterdir() if p.is_file()) == ["drafts.md"]
    assert drafts.PROMPT_PATH == PROMPT == brief.DRAFT_PROMPT_PATH


def test_sha_in_the_brief_equals_the_sha_of_the_file(tmp_path):
    row = {"decision_day": DAY, "asset": "BTC", "mark": 76000.0, "mark_bar_open_utc": f"{DAY} 09:00:00+00:00",
           "data_age_h": 0.1, "sigma_1d": 0.02, "trend": 1, "k": 1.0446, "buy": 74400.0, "sell": 77600.0,
           "half_width_pct": 2.1, "usdcad": 1.40}
    (tmp_path / f"{DAY}.csv").write_text(",".join(HEADER) + "\n" + ",".join(str(row.get(c, "")) for c in HEADER) + "\n")
    res = brief.generate(DAY, 50000.0, sheet_path=tmp_path / f"{DAY}.csv", trades_path=tmp_path / "t.csv",
                         briefs_dir=tmp_path / "b")
    want = PROMPT_SHA256                                                      # audit R27: a literal, not the file
    assert hashlib.sha256(PROMPT.read_bytes()).hexdigest() == want
    for text in (res["full"], res["public_path"].read_text()):
        got = re.search(r"agent/prompts/drafts\.md` SHA-256 `([0-9a-f]{64})`", text)
        assert got and got.group(1) == want


def test_prompt_matches_playbook_v21():
    t = PROMPT.read_text()
    assert "50% exits" not in t and "0.59" not in t
    assert "100% of the position exits at U_h, by a resting take-profit" in t
    assert "1 stop · 2 target" in t and "3 trend flip" in t and "4 time stop" in t
    assert "set at fill and frozen" in t
    assert "C12b" in t and "0.113" in t


def test_the_prompt_file_has_the_literal_v21e_sha():
    """Audit R27: the comparison is against a literal, so editing the prompt fails here."""
    assert hashlib.sha256(PROMPT.read_bytes()).hexdigest() == PROMPT_SHA256
