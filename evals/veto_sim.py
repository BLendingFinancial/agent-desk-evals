"""agent.veto_sim — replay rejected drafts, and approved rows as a check (Mandate v2.1 Criterion 2 (c), task 8).

    python -m agent.veto_sim                  # replay, write journal/rejected.csv and journal/replay_approved.csv
    python -m agent.veto_sim --dry-run        # replay and print, write nothing

Mandate v2.1: "every rejected draft is replayed by the committed simulator (fill if the session low after the
placement window is at or below the entry limit; then the same bracket and time stop); its synthetic y is stored
beside the live rows and scored as a separate BSS. None of these enters the pass condition."

The rules, fixed here before any number is read:

  cohort      REJECTED  a draft in journal/briefs/DATE.drafts.csv whose draft_id no journal row carries, for a day
                        whose desk window has closed (after 08:30 ET). APPROVED  a journal row, replayed with its own
                        ticket levels as a CHECK on the simulator against what the venue did, split by its task 12
                        desk-timing tag (on_time / late_place / late_desk). Rows and drafts opened before playbook
                        v2.0 are excluded and listed: their exits (the 50% split, the trail) are not this bracket.
  added 10 Oct 2026 (MacK), before these cohorts' numbers were read:
              LATE_DESK_UNAPPROVED  drafts with no journal row on LATE_DESK_UNAPPROVED_DAYS (25 and 26 Sep 2026: the
                        operator was absent; Mandate v2.2 criterion 5 — "days with a draft and no approval are recorded
                        as late_desk and scored by the veto simulator"). Not a veto: kept out of the veto BSS.
              PLACED_WITHOUT_APPROVE  orders placed with no approval (28 and 29 Sep 2026): journal rows tagged
                        placed_without_approve with no approval time, and breach drafts with no row (29 Sep d1),
                        replayed from their frozen-draft levels. A breach, not a veto: its own line, never scored.
  fill        the entry is a limit at entry_planned. Filled at the first cached hourly bar that OPENS at or after
              08:30 ET on the decision day and before the next 06:00 ET mark (a day order) whose low is at or below
              it. Bars open on the hour, so the first bar that can fill is 09:00 ET: the 08:30–09:00 half hour is not
              seen, which can only miss a fill, never invent one.
  exits       from the fill, the same bracket: a bar whose low reaches the stop exits `stop` (y 0); a bar whose
              high reaches the target exits `target` (y 1); a bar that does both counts as the stop. In the FILL bar
              only the stop counts — the high may have come before the fill, and a TP is armed only by the fill.
              At each 06:00 ET mark after the fill, the committed sheet's T = −1 exits `trend_flip` (y 0); at the
              mark of the time-stop date (schema.time_stop_date, as the sync computes it for live rows) the row
              exits `time_stop` (y 0). y = 1 only for the target, as in Criterion 2.
  data        hourly bars from the parquet cache (read only, never fetched; agent.rejected.cached_hourly), T from
              the committed daily sheets. The cache must reach the exit, else the row is `open` and y is blank.

  added 15 Oct 2026 (playbook v2.1e, DRAFT), the third arm beside the human veto:
              MODEL_PROPOSE / MODEL_DECLINE  every mechanical draft (a drafts.csv row whose notes carry
                        model_opinion=, written only while config.MECHANICAL_DRAFTS is True), approved or not, replayed
                        from its frozen-draft levels and split by what the model said about that asset. The model's
                        p_win where it proposed, the baseline where it declined (the row's own ex_ante_p_win either
                        way). Written to journal/replay_model.csv; never part of the veto BSS or the pass condition.
              MODEL_DECLINE_CAP_BOUND  a decline on a day the model had already proposed two assets (the prompt's
                        own cap; DAY.drafts.raw.json model_opinion): it may mean "the cap", not "no", so it is
                        reported apart from model_decline.

Output is DERIVED data, recomputed whole on every run from committed inputs and the cache; both CSVs are committed
so the tear sheet's numbers are reproducible without the cache.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import json
import re
from dataclasses import dataclass, asdict, fields
from pathlib import Path
from zoneinfo import ZoneInfo

from agent import brief, config, orders
from journal import csvio, schema

ET = ZoneInfo("America/New_York")
REJECTED_OUT = config.ROOT / "journal" / "rejected.csv"
APPROVED_OUT = config.ROOT / "journal" / "replay_approved.csv"
MODEL_OUT = config.ROOT / "journal" / "replay_model.csv"
MODEL_COHORTS = ("model_propose", "model_decline", "model_decline_cap_bound", "model_unavailable")
PROMPT_DRAFT_CAP = 2          # agent/prompts/drafts.md: "Propose at most 2 drafts" (the prompt is unchanged by v2.1e)
PLACEMENT_END_ET = (8, 30)
LATE_DESK_UNAPPROVED = "late_desk_unapproved"
PLACED_WITHOUT_APPROVE = "placed_without_approve"
LATE_DESK_UNAPPROVED_DAYS = ("2026-09-25", "2026-09-26")   # MacK, 10 Oct 2026: no approval, operator absent


@dataclass
class Replay:
    cohort: str                   # rejected | late_desk_unapproved | placed_without_approve (drafts file);
                                  # on_time | late_place | late_desk | untimed | placed_without_approve (rows file)
    day: str
    draft_id: str
    asset: str
    horizon_days: int
    entry: float
    stop: float
    target: float
    ex_ante_p_win: float
    p_win_baseline: float | None
    synthetic_fill_utc: str = ""
    synthetic_exit_utc: str = ""
    synthetic_exit_reason: str = ""  # unfilled | stop | target | trend_flip | time_stop | open | no_bars
    synthetic_y: str = ""            # "1" | "0" | "" (not filled, or not settled)
    live_filled: str = ""            # approved rows only
    live_exit_reason: str = ""
    live_y: str = ""
    agree: str = ""                  # approved rows only: "true" | "false" | "" (live row still open)


COLUMNS = [f.name for f in fields(Replay)]


def _utc(t) -> str:
    return t.to_pydatetime().astimezone(dt.timezone.utc).isoformat(timespec="seconds") if hasattr(t, "to_pydatetime") \
        else t.astimezone(dt.timezone.utc).isoformat(timespec="seconds")


def placement_end_utc(day: str) -> dt.datetime:
    """The desk close on `day`: 08:30 ET before 29 Sep 2026, 06:30 ET from it (playbook v2.1a,
    journal.schema.desk_window_et). PLACEMENT_END_ET is the pre-v2.1a value, kept for reference."""
    from journal import schema
    d = dt.date.fromisoformat(day)
    return dt.datetime(d.year, d.month, d.day, *schema.desk_window_et(day)[1], tzinfo=ET).astimezone(dt.timezone.utc)


def replay(r: Replay, bars, trend_fn) -> Replay:
    """Fill and exit one row in place. `bars`: hourly frame (UTC index = bar OPEN, columns high/low) or None;
    trend_fn(asset, iso_day) -> T or None."""
    import pandas as pd
    if bars is None or not len(bars):
        r.synthetic_exit_reason = "no_bars"
        return r
    if not (r.entry > 0 and 0 < r.stop < r.entry and r.horizon_days > 0):
        r.synthetic_exit_reason = "no_levels"
        return r
    start = pd.Timestamp(placement_end_utc(r.day))
    expiry = pd.Timestamp(orders.mark_utc((dt.date.fromisoformat(r.day) + dt.timedelta(days=1)).isoformat()))
    if bars.index[-1] + pd.Timedelta(hours=1) < expiry:
        r.synthetic_exit_reason = "open"                  # the day order's life is not in the cache yet
        return r
    w = bars[(bars.index >= start) & (bars.index < expiry)]
    hit = w[w["low"] <= r.entry]
    if not len(hit):
        r.synthetic_exit_reason = "unfilled"
        return r
    fill_t = hit.index[0]
    r.synthetic_fill_utc = _utc(fill_t)
    fill_day = schema.exit_decision_day(fill_t.to_pydatetime())   # the decision day the fill belongs to
    tsd = schema.time_stop_date(fill_t.to_pydatetime().astimezone(ET).date(), r.horizon_days)
    # marks after the fill, up to and including the time stop's, each checked AFTER the bars that close by it
    marks = []
    d = dt.date.fromisoformat(fill_day) + dt.timedelta(days=1)
    while d.isoformat() <= tsd:
        marks.append((pd.Timestamp(orders.mark_utc(d.isoformat())), d.isoformat()))
        d += dt.timedelta(days=1)
    last_close = bars.index[-1] + pd.Timedelta(hours=1)
    seg_start = fill_t
    for mark_t, mark_day in marks:
        seg = bars[(bars.index >= seg_start) & (bars.index < mark_t)]      # bars that CLOSE by this mark
        for t, row in seg.iterrows():
            if row["low"] <= r.stop:
                return _exit(r, t + pd.Timedelta(hours=1), "stop")
            if t != fill_t and r.target > 0 and row["high"] >= r.target:
                return _exit(r, t + pd.Timedelta(hours=1), "target")
        if last_close < mark_t:
            r.synthetic_exit_reason = "open"              # the cache ends before this mark: not settled, not guessed
            return r
        if mark_day == tsd:
            return _exit(r, mark_t, "time_stop")
        if trend_fn(r.asset, mark_day) == -1:
            return _exit(r, mark_t, "trend_flip")
        seg_start = mark_t
    raise AssertionError("the time-stop mark is always the last mark")         # tsd > the fill's decision day


def _exit(r: Replay, t, reason: str) -> Replay:
    r.synthetic_exit_utc = _utc(t)
    r.synthetic_exit_reason = reason
    r.synthetic_y = "1" if reason == "target" else "0"
    return r


# --- cohorts --------------------------------------------------------------------------------------------------

def _desk_closed(day: str, now: dt.datetime) -> bool:
    return now >= placement_end_utc(day)


def rejected_drafts(briefs_dir: Path, trades: list[schema.TradeRow], now: dt.datetime,
                    breach_ids: frozenset = frozenset()) -> tuple[list[Replay], list[str]]:
    """(eligible rejected drafts as Replays, excluded draft ids with the reason). `breach_ids`: drafts placed without
    approve (rejected_drafts.csv reason placed_without_approve) — a breach, not a veto, so never replayed."""
    taken = {r.trade_id for r in trades}
    for r in trades:                                  # a row approved under another id still names its draft
        m = re.search(r"(?:^|;)draft_id=([^;]+)", r.notes or "")
        if m:
            taken.add(m.group(1))
    out, excluded = [], []
    for path in sorted(glob.glob(str(Path(briefs_dir) / "????-??-??.drafts.csv"))):
        day = Path(path).name[:10]
        if not _desk_closed(day, now):
            continue
        with open(path, newline="") as fh:
            for d in csv.DictReader(fh):
                did = d.get("draft_id", "")
                if not did or did in taken:
                    continue
                row = schema._coerce(dict(d))
                if not schema.is_v2(row):
                    excluded.append(f"{did} (drafted before playbook v2.0)")
                    continue
                cohort = (PLACED_WITHOUT_APPROVE if did in breach_ids
                          else LATE_DESK_UNAPPROVED if day in LATE_DESK_UNAPPROVED_DAYS else "rejected")
                out.append(Replay(cohort, day, did, row.asset, row.horizon_days, row.entry_planned, row.stop,
                                  row.target, row.ex_ante_p_win, row.p_win_baseline))
    return out, excluded


def model_arm(briefs_dir: Path, now: dt.datetime) -> list[Replay]:
    """v2.1e's third arm: every mechanical draft of a closed desk day, cohort model_<opinion>."""
    out = []
    for path in sorted(glob.glob(str(Path(briefs_dir) / "????-??-??.drafts.csv"))):
        day = Path(path).name[:10]
        if not _desk_closed(day, now):
            continue
        try:
            ops = json.loads(Path(path[:-len(".csv")] + ".raw.json").read_text()).get("model_opinion") or {}
        except (OSError, ValueError):
            ops = {}
        n_proposed = sum(1 for o in ops.values() if isinstance(o, dict) and o.get("opinion") == "propose")
        with open(path, newline="") as fh:
            for d in csv.DictReader(fh):
                m = re.search(r"(?:^|;)model_opinion=([a-z]+)", d.get("notes") or "")
                if not m or not d.get("draft_id"):
                    continue
                row = schema._coerce(dict(d))
                cohort = f"model_{m.group(1)}"
                if cohort == "model_decline" and n_proposed >= PROMPT_DRAFT_CAP:
                    cohort = "model_decline_cap_bound"
                out.append(Replay(cohort, day, d["draft_id"], row.asset, row.horizon_days,
                                  row.entry_planned, row.stop, row.target, row.ex_ante_p_win, row.p_win_baseline))
    return out


def live_y(row: schema.TradeRow) -> tuple[str, str, str]:
    """(filled, exit reason, y) for an approved row, as Criterion 2 scores it."""
    if row.exit_reason == "unfilled":
        return "false", "unfilled", ""
    if not row.ts_fill_utc:
        return "", "", ""
    if not row.ts_exit_utc:
        return "true", "", ""
    return "true", row.exit_reason, ("1" if row.exit_reason == "target" else "0")


def approved_rows(trades: list[schema.TradeRow], now: dt.datetime) -> tuple[list[Replay], list[str]]:
    out, excluded = [], []
    for row in trades:
        day = schema.decision_day_of(row)
        if not day or not _desk_closed(day, now):
            continue
        if not schema.is_v2(row):
            excluded.append(f"{row.trade_id} (opened before playbook v2.0)")
            continue
        unapproved = "placed_without_approve" in (row.notes or "") and not row.approved_at_utc
        rp = Replay(PLACED_WITHOUT_APPROVE if unapproved else (row.entry_timing or "untimed"), day, row.trade_id,
                    row.asset, row.horizon_days, row.entry_planned, row.stop, row.target, row.ex_ante_p_win,
                    row.p_win_baseline)
        rp.live_filled, rp.live_exit_reason, rp.live_y = live_y(row)
        out.append(rp)
    return out, excluded


def _agree(r: Replay) -> str:
    if r.live_filled == "false":
        return "true" if r.synthetic_exit_reason == "unfilled" else "false"
    if r.live_filled == "true" and r.live_y in ("0", "1"):
        if r.synthetic_y in ("0", "1"):
            return "true" if r.synthetic_y == r.live_y else "false"
        return "false" if r.synthetic_exit_reason == "unfilled" else ""
    return ""


def run(*, briefs_dir: Path | None = None, trades_path: Path | None = None, bars_fn=None, trend_fn=None,
        now: dt.datetime | None = None) -> dict:
    from agent import kraken_sync, rejected
    briefs_dir = Path(briefs_dir or brief.BRIEFS_DIR)
    trades_path = Path(trades_path or brief.TRADES_CSV)
    trades = schema.read_rows(trades_path)
    from journal import calibration
    breach_ids = frozenset(r.draft_id for r in calibration.read_rejected(trades_path.parent / calibration.REJECTED_CSV)
                           if r.reason == calibration.PLACED_WITHOUT_APPROVE)
    bars_fn = bars_fn or rejected.cached_hourly
    trend_fn = trend_fn or (lambda a, d: kraken_sync.trend_from_sheets()(a, dt.date.fromisoformat(d)))
    now = now or dt.datetime.now(dt.timezone.utc)
    rej, ex_r = rejected_drafts(briefs_dir, trades, now, breach_ids)
    app, ex_a = approved_rows(trades, now)
    mod = model_arm(briefs_dir, now)
    cache = {}
    for r in rej + app + mod:
        if r.asset not in cache:
            cache[r.asset] = bars_fn(r.asset)
        replay(r, cache[r.asset], trend_fn)
    for r in app:
        r.agree = _agree(r)
    return {"rejected": rej, "approved": app, "model": mod, "excluded": ex_r + ex_a}


def write(res: dict, rejected_out: Path | None = None, approved_out: Path | None = None,
          model_out: Path | None = None) -> list[Path]:
    paths = []
    pairs = [(res["rejected"], rejected_out or REJECTED_OUT), (res["approved"], approved_out or APPROVED_OUT)]
    if res.get("model"):                         # v2.1e: only once a mechanical draft exists
        pairs.append((res["model"], model_out or MODEL_OUT))
    for rows, path in pairs:
        csvio.atomic_write(Path(path), COLUMNS, [asdict(r) for r in rows])
        paths.append(Path(path))
    return paths


def read(path: Path) -> list[Replay]:
    if not Path(path).exists():
        return []
    out = []
    with Path(path).open(newline="") as fh:
        for d in csv.DictReader(fh):
            b = d.get("p_win_baseline")
            out.append(Replay(**{**d, "horizon_days": int(float(d["horizon_days"] or 0)),
                                 "entry": float(d["entry"] or 0), "stop": float(d["stop"] or 0),
                                 "target": float(d["target"] or 0), "ex_ante_p_win": float(d["ex_ante_p_win"] or 0),
                                 "p_win_baseline": float(b) if b not in ("", None, "None") else None}))
    return out


def report(res: dict) -> list[str]:
    L = [f"rejected drafts replayed: {len(res['rejected'])}"]
    for r in res["rejected"]:
        L.append(f"  {r.draft_id} {r.asset}: {r.synthetic_exit_reason or '?'} y={r.synthetic_y or '-'}")
    L.append(f"approved rows replayed (check against live): {len(res['approved'])}")
    for r in res["approved"]:
        L.append(f"  {r.draft_id} {r.asset} [{r.cohort}]: synthetic {r.synthetic_exit_reason or '?'} "
                 f"(fill {r.synthetic_fill_utc or '-'}) · live {r.live_exit_reason or 'open'} · agree {r.agree or 'n/a'}")
    scored = [r for r in res["approved"] if r.agree in ("true", "false")]
    L.append(f"agreement: {sum(r.agree == 'true' for r in scored)}/{len(scored)} approved rows")
    for c in MODEL_COHORTS:
        rows = [r for r in res.get("model", []) if r.cohort == c]
        settled = [r for r in rows if r.synthetic_y in ("0", "1")]
        if rows:
            hit = f"{sum(r.synthetic_y == '1' for r in settled)}/{len(settled)}" if settled else "n/a"
            L.append(f"model arm · {c.removeprefix('model_').replace('_', ' ')}: {len(rows)} drafts, "
                     f"{sum(bool(r.synthetic_fill_utc) for r in rows)} synthetic fills, target hits {hit}")
    if res["excluded"]:
        L.append("excluded: " + "; ".join(res["excluded"]))
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Replay rejected drafts and approved rows (Mandate v2.1 C2(c))")
    ap.add_argument("--dry-run", action="store_true", help="print only; write nothing")
    a = ap.parse_args(argv)
    res = run()
    print("\n".join(report(res)))
    if not a.dry_run:
        for p in write(res):
            print(f"written: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
