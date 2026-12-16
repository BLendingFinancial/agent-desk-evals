"""Playbook v2.1e (DRAFT, 15 Oct 2026) behind config.MECHANICAL_DRAFTS: a draft for every asset at T = +1 that passes
the code gates, whatever the model returns; the model's output is recorded as model_opinion and never applied; the
fixed asset order and MAX_DRAFTS still bind; agent.veto_sim scores the model as a third arm (tmp paths only)."""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys

import pytest

from agent import config, drafts, veto_sim
from journal import schema

DAY = "2026-10-14"                                    # a Wednesday: no weekend factor
EQUITY = 50_000.0
HEADER = ["run_at_utc", "decision_day", "asset", "band_config", "mark", "mark_bar_open_utc", "data_age_h",
          "sigma_1d_realized", "sigma_1d_blended", "sigma_1d_band", "sigma_1d", "trend", "k", "buy", "sell",
          "half_width_pct", "usdcad"]
#          mark      σ_1d    L        U
ROWS = {"BTC": (76000.0, 0.030, 74400.0, 77600.0), "ETH": (2500.0, 0.035, 2410.0, 2590.0),
        "SOL": (140.0, 0.040, 134.0, 146.0), "AVAX": (10.0, 0.045, 9.5, 10.5)}


def _sheet(path, trend):
    lines = [",".join(HEADER)]
    for a, (mark, sig, L, U) in ROWS.items():
        row = {"decision_day": DAY, "asset": a, "band_config": "PARKINSON", "mark": mark,
               "mark_bar_open_utc": f"{DAY} 10:00:00+00:00", "data_age_h": 0.1, "sigma_1d_realized": sig,
               "sigma_1d_band": sig, "sigma_1d": sig, "trend": trend.get(a, 0), "k": config.K_LIVE[a], "buy": L,
               "sell": U, "half_width_pct": 2.0, "usdcad": 1.40}
        lines.append(",".join(str(row.get(c, "")) for c in HEADER))
    path.write_text("\n".join(lines) + "\n")


def _model(*assets, p=0.6):
    return lambda s, u: json.dumps({"drafts": [
        {"asset": a, "side": "long", "thesis_type": "technical", "thesis": f"{a} holds the lower band",
         "horizon_days": 10, "target_type": "band", "ex_ante_p_win": p, "entry_reference": "engine_L"}
        for a in assets]})


def _run(tmp_path, trend, model_fn):
    _sheet(tmp_path / f"{DAY}.csv", trend)
    return drafts.generate_drafts(DAY, EQUITY, sheet_path=tmp_path / f"{DAY}.csv", trades_path=tmp_path / "t.csv",
                                  vendor_out_dir=tmp_path, briefs_dir=tmp_path / "b", pdf_dir=tmp_path / "p",
                                  brief_text="(brief)", model_fn=model_fn)


def _csv(tmp_path):
    with (tmp_path / "b" / f"{DAY}.drafts.csv").open(newline="") as fh:
        return list(csv.DictReader(fh))


def _raw(tmp_path):
    return json.loads((tmp_path / "b" / f"{DAY}.drafts.raw.json").read_text())


@pytest.fixture
def mechanical(monkeypatch):
    monkeypatch.setattr(config, "MECHANICAL_DRAFTS", True)


def test_the_flag_is_a_plain_bool_in_config():
    import re
    src = (config.REPO_ROOT / "agent" / "config.py").read_text()
    assert re.search(r"^MECHANICAL_DRAFTS = (True|False)$", src, re.M)      # one line, flipped by ratification


@pytest.mark.model_gated
def test_each_draft_carries_its_own_p_win_grid(tmp_path):
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _model("BTC", "ETH"))
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]
    grids = [d["p_win_grid"] for d in out["drafts"]]
    for d in out["drafts"]:
        assert d["p_win_grid"] == schema.p_win_allowed(d["p_win_baseline"])
        assert d["p_win_off_grid"] is False
    assert grids[0] != grids[1]                       # two baselines: before the fix both carried the second's
    private = (tmp_path / "b" / f"{DAY}.md").read_text()
    for d in out["drafts"]:
        assert f"{d['p_win_grid'][0]:.4f}" in private or f"{d['p_win_grid'][0]}" in private


@pytest.mark.parametrize("reply", [_model(), _model("SOL"), lambda s, u: "not json at all"])
def test_two_t_plus_1_assets_yield_two_drafts_whatever_the_model_returns(tmp_path, mechanical, reply):
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, reply)
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]
    assert [r["asset"] for r in _csv(tmp_path)] == ["BTC", "ETH"]


def test_a_decline_is_recorded_and_not_applied(tmp_path, mechanical):
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _model("ETH", p=0.6))
    rows = {r["asset"]: r for r in _csv(tmp_path)}
    assert rows["BTC"]["model_opinion"] == "decline" and "model_opinion=decline" in rows["BTC"]["notes"]
    assert rows["ETH"]["model_opinion"].startswith("propose: ETH holds the lower band")
    assert "model_opinion=propose" in rows["ETH"]["notes"]
    btc, eth = (d for d in out["drafts"])
    assert btc["ex_ante_p_win"] == pytest.approx(btc["p_win_baseline"], abs=1e-4)   # declined: the baseline
    assert eth["ex_ante_p_win"] > eth["p_win_baseline"] + 0.01                     # proposed: the model's, on grid
    raw = _raw(tmp_path)
    assert raw["mechanical"] is True and raw["model_opinion"]["BTC"]["opinion"] == "decline"
    assert raw["model_opinion"]["ETH"]["opinion"] == "propose" and raw["model_opinion"]["SOL"]["opinion"] == "decline"
    public = (tmp_path / "b" / f"{DAY}.public.md").read_text()
    assert "model decline" in public and "holds the lower band" not in public        # no model text in public


def test_a_failed_model_call_is_unavailable_not_a_gate(tmp_path, mechanical):
    out = _run(tmp_path, {"BTC": 1}, lambda s, u: "garbage")
    assert [d["asset"] for d in out["drafts"]] == ["BTC"]
    assert _raw(tmp_path)["model_opinion"]["BTC"]["opinion"] == "unavailable"


def test_asset_order_and_max_drafts_still_bind(tmp_path, mechanical):
    out = _run(tmp_path, {"BTC": 1, "ETH": 1, "SOL": 1, "AVAX": 1}, _model("AVAX", "SOL"))
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]             # fixed order, not the model's
    gates = _raw(tmp_path)["gates"]
    assert gates["SOL"] == gates["AVAX"] == f"MAX_DRAFTS={config.MAX_DRAFTS} cap"


def test_held_and_open_assets_get_no_mechanical_draft(tmp_path, mechanical):
    out = _run(tmp_path, {"BTC": 0, "ETH": -1, "SOL": 1}, _model("BTC", "ETH"))
    assert [d["asset"] for d in out["drafts"]] == ["SOL"]


def test_the_floor_is_a_draft_time_gate(tmp_path, mechanical, monkeypatch):
    monkeypatch.setitem(ROWS, "BTC", (76000.0, 0.20, 74400.0, 77600.0))   # stop 95%: notional far under 2%
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _model())
    assert [d["asset"] for d in out["drafts"]] == ["ETH"]
    assert _raw(tmp_path)["gates"]["BTC"].startswith("§11 #3 floor")


@pytest.mark.model_gated
def test_the_flag_off_keeps_the_model_as_the_gate(tmp_path):
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _model())
    assert out["drafts"] == [] and _raw(tmp_path)["mechanical"] is False
    assert "model_opinion" not in (tmp_path / "b" / f"{DAY}.drafts.csv").read_text().splitlines()[0]


def test_veto_sim_scores_the_model_as_a_third_arm(tmp_path, mechanical):
    _run(tmp_path, {"BTC": 1, "ETH": 1}, _model("ETH"))
    after = dt.datetime(2026, 10, 14, 12, 0, tzinfo=dt.timezone.utc)          # desk closed (06:30 ET = 10:30 UTC)
    arm = veto_sim.model_arm(tmp_path / "b", after)
    assert {(r.asset, r.cohort) for r in arm} == {("BTC", "model_decline"), ("ETH", "model_propose")}
    assert veto_sim.model_arm(tmp_path / "b", dt.datetime(2026, 10, 14, 10, 0, tzinfo=dt.timezone.utc)) == []


def test_a_decline_after_two_proposals_is_cap_bound(tmp_path, mechanical):
    _run(tmp_path, {"BTC": 1, "ETH": 1, "SOL": 1}, _model("SOL", "AVAX"))    # the model used its two
    after = dt.datetime(2026, 10, 14, 12, 0, tzinfo=dt.timezone.utc)
    arm = veto_sim.model_arm(tmp_path / "b", after)
    assert {(r.asset, r.cohort) for r in arm} == {("BTC", "model_decline_cap_bound"),
                                                ("ETH", "model_decline_cap_bound")}
    res = {"rejected": [], "approved": [], "model": arm, "excluded": []}
    assert any(l.startswith("model arm · decline cap bound: 2 drafts") for l in veto_sim.report(res))


def test_a_pre_v21_day_gets_its_mechanical_drafts_too(tmp_path, mechanical, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "DAY", "2026-09-17")            # before v2.1: invalidation required
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _model())
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]


class _FakeAPIError(Exception):
    """Stands in for anthropic.APIError: an Exception that is not a RuntimeError (audit T2)."""


def _raising(s, u):
    raise _FakeAPIError("rate_limit_error: 429")


def test_an_sdk_error_does_not_crash_and_mechanical_drafts_still_come(tmp_path, mechanical):
    import anthropic
    assert not issubclass(anthropic.APIError, RuntimeError)          # why T2 existed
    out = _run(tmp_path, {"BTC": 1, "ETH": 1}, _raising)
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]
    raw = _raw(tmp_path)
    assert raw["model_failed"] is True and raw["model_opinion"]["BTC"]["opinion"] == "unavailable"
    assert any(d.startswith("model call failed: _FakeAPIError") for d in out["dropped"])


@pytest.mark.model_gated
def test_an_sdk_error_with_the_flag_off_is_recorded_not_raised(tmp_path):
    out = _run(tmp_path, {"BTC": 1}, _raising)
    assert out["drafts"] == [] and _raw(tmp_path)["model_failed"] is True


# --- audit T15: one mechanical draft, end to end, on the live rule ----------------------------------------------

def test_a_mechanical_draft_runs_through_freeze_approve_and_the_executors_validate_path(tmp_path):
    """No flag patched: config.MECHANICAL_DRAFTS is the committed value (True since v2.1e). A day on the 06:10–06:30
    window; the model declines everything; code drafts BTC and ETH; MacK approves d1 at 06:20 ET on its baseline
    p_win; the 06:31 executor gates it and sends ONE validate=true AddOrder (mocked transport), nothing live."""
    from agent import approve, executor, freeze, kraken_sync as ks, orders
    from agent.tests.test_executor import Venue, WriteVenue
    assert config.MECHANICAL_DRAFTS is True and config.EXEC_LIVE is False
    day = "2026-10-16"
    _sheet(tmp_path / f"{day}.csv", {"BTC": 1, "ETH": 1})
    lines = (tmp_path / f"{day}.csv").read_text().replace(DAY, day)
    (tmp_path / f"{day}.csv").write_text(lines)
    out = drafts.generate_drafts(day, EQUITY, sheet_path=tmp_path / f"{day}.csv", trades_path=tmp_path / "trades.csv",
                                 vendor_out_dir=tmp_path, briefs_dir=tmp_path / "b", pdf_dir=tmp_path / "p",
                                 brief_text="(brief)", model_fn=lambda s, u: '{"drafts": []}')
    assert [d["asset"] for d in out["drafts"]] == ["BTC", "ETH"]
    freeze.record(day, tmp_path / "b", now=dt.datetime(2026, 10, 16, 10, 12, tzinfo=dt.timezone.utc))
    res = approve.approve(day, f"{day}-d1", [], EQUITY, drafts_csv=tmp_path / "b" / f"{day}.drafts.csv",
                          trades_path=tmp_path / "trades.csv", now=f"{day}T10:20:00+00:00", vendor_out_dir=tmp_path)
    assert res["ok"], res["breaches"]
    [row] = schema.read_rows(tmp_path / "trades.csv")
    assert row.asset == "BTC" and abs(row.ex_ante_p_win - row.p_win_baseline) < 1e-4
    w = WriteVenue()
    run = executor.run(day, journal_dir=tmp_path, daily_dir=tmp_path, client=ks.KrakenReadOnly(Venue(usd="36000")),
                       now=dt.datetime(2026, 10, 16, 10, 31, tzinfo=dt.timezone.utc),
                       submit=lambda p: executor.submit_validate(p, transport=w))
    [r] = run["rows"]
    assert r["row_id"] == f"{day}-d1" and r["action"] == "entry" and r["accepted"] == "true", r
    assert r["venue_accepted"] == "true"
    [(path, sent)] = w.calls
    legs = {l["leg"]: l for l in orders.read_orders(tmp_path / "orders.csv")}
    assert path == "/0/private/AddOrder" and sent["validate"] == "true"
    assert sent["pair"] == "XBTUSD" and sent["price"] == legs["entry"]["price"] and sent["volume"] == legs["entry"]["qty"]
