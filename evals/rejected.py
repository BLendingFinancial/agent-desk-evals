"""agent.rejected — settle the v2.0 §9 `rejected` cohort against the price cache.

A draft the desk did not take is scored only when its outcome is OBSERVABLE: its entry level was touched
within h. `journal.calibration` records and scores those rows but reads no prices — this module is the
resolver it takes, and the walk is over the cached hourly bars only (`data/prices/{asset}_1h.parquet`,
read, never fetched), so a settled row is a fact about bars already on disk.

The window, by CLAUDE.md rule 4 and the playbook's own timing:
  start   the first tradeable bar after the draft day's 06:00 ET mark — the bar opening at mark + 1h, the
          same bar a real entry order would have been active from
  end     the 06:00 ET mark of the row's time-stop date (h DECISION days after the draft day, weekdays,
          journal.schema.time_stop_date) — entries are day orders, but the h-day window is what `p_win`
          was a forecast about, so the touch is looked for over the whole window
  closed  the cache must reach the end of the window; until it does the row stays unsettled, never guessed

The outcome, on a long:
  touched  some bar's low <= the draft's entry level
  won      from the touch bar onward, the high reaches the target before any low reaches the stop. Both in
           one bar counts as the stop first (the same conservative convention Stage 2f uses). Neither by the
           end of the window is NOT a win: `p_win` forecast the target before the stop within h.

Nothing here writes a journal row or touches trades.csv; it only fills in `entry_touched` / `won` on
journal/rejected_drafts.csv, and only for rows that have neither.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from agent import config, orders
from journal import calibration, schema

REPO = config.ROOT
PRICES = REPO / "data" / "prices"


def cached_hourly(asset: str, verify: bool = True):
    """The cached hourly frame for `asset` (UTC index, open/high/low/close), or None when there is no cache.
    Read-only: this never fetches.

    The cache is gitignored, so before a settled outcome is computed from it the file is checked against the
    committed fingerprint (agent.bars_manifest, review follow-up item 7): a file whose bytes no longer hash to
    what the mark recorded raises rather than quietly producing a result nobody can reproduce."""
    import pandas as pd
    path = PRICES / f"{asset}_1h.parquet"
    if not path.exists():
        return None
    if verify:
        from agent import bars_manifest
        bars_manifest.verify_file(path)
    return pd.read_parquet(path, columns=["high", "low"])


def window(draft: calibration.RejectedDraft) -> tuple[dt.datetime, dt.datetime]:
    """(start, end) in UTC: the first tradeable bar after the draft day's mark, to the mark of its time stop."""
    start = orders.mark_utc(draft.day) + dt.timedelta(hours=1)
    end = orders.mark_utc(schema.time_stop_date(draft.day, draft.horizon_days))
    return start, end


def outcome(draft: calibration.RejectedDraft, bars_fn=cached_hourly) -> tuple[bool | None, bool | None]:
    """(entry_touched, won) for one draft, or (None, None) when the cache does not cover the whole window.
    `bars_fn(asset)` returns an hourly frame with `high`/`low` on a UTC index."""
    import pandas as pd
    if not (draft.entry_planned > 0 and draft.stop > 0 and draft.horizon_days > 0):
        return None, None
    bars = bars_fn(draft.asset)
    if bars is None or not len(bars):
        return None, None
    start, end = window(draft)
    if bars.index[-1] < pd.Timestamp(end):
        return None, None                                  # the window has not closed in the cache yet
    w = bars[(bars.index >= pd.Timestamp(start)) & (bars.index < pd.Timestamp(end))]
    if not len(w):
        return None, None
    lows, highs = w["low"].to_numpy(), w["high"].to_numpy()
    touch = None
    for i, lo in enumerate(lows):
        if lo <= draft.entry_planned:
            touch = i
            break
    if touch is None:
        return False, None                                 # never filled: observable, and not scored
    if draft.target <= 0:                                  # a `time` row has no target to reach
        return True, None
    for i in range(touch, len(w)):
        if lows[i] <= draft.stop:
            return True, False                             # stop first (both in one bar counts as stop)
        if highs[i] >= draft.target:
            return True, True
    return True, False                                     # neither by h: the target was not reached in time


def settle(path: Path, bars_fn=cached_hourly) -> dict:
    """Settle every unsettled row in `path` whose window has closed. Writes the file only when something
    changed. Returns a count summary; the cohort's own numbers come from calibration.rejected_cohort."""
    rows = calibration.read_rejected(path)
    if not rows:
        return {"rows": 0, "settled": 0, "unsettled": 0}
    n = calibration.settle_rejected(rows, lambda d: outcome(d, bars_fn))
    if n:
        calibration.write_rejected(path, rows)
    return {"rows": len(rows), "settled": n,
            "unsettled": sum(1 for r in rows if r.entry_touched is None),
            "observable": sum(1 for r in rows if r.observable)}
