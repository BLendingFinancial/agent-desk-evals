"""Forecast calibration for DISC trades — playbook v1.7 C2/C3, v2.0 §9.

Measures whether the trader's ex-ante numbers are honest. None of this is
Sharpe/Sortino/Calmar/PF/maxDD/R (those live in rangeengine.metrics only).
Inputs are closed rows with realized_R already set from rangeengine.metrics.

v2.0 §9 adds the `rejected` cohort: a draft the desk did not take, whose outcome is OBSERVABLE — its entry
level was touched within h — is scored with the model's stated p_win, in a cohort of its own. It never enters
the promotion rule's count and never mixes with the closed trades; it exists so the model's resolution is
measured on what it proposed, not only on what was approved.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, asdict, fields as _fields
from pathlib import Path
from statistics import mean
from typing import Callable, Iterable

from . import schema
from .schema import TradeRow

P_BUCKETS = [(0.0, 0.4), (0.4, 0.55), (0.55, 0.7), (0.7, 1.01)]
R_BUCKETS = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, 1e9)]
BRIER_TRIGGER = 0.25          # coin flip; C3
HIGH_R_MIN_REALIZED = 0.5     # mean realized R in ex-ante R>=2 bucket; C3
TRIGGER_WINDOW = 40


def closed(rows: Iterable[TradeRow]) -> list[TradeRow]:
    """Scored trades. An `unfilled` row (cancelled day order) is never a trade, even if R were set."""
    return [r for r in rows if r.realized_R is not None and r.exit_reason and r.exit_reason != "unfilled"]


def eligible(rows: Iterable[TradeRow]) -> list[TradeRow]:
    """Calibration-eligible rows (Mandate v2 Criterion 2, amended v2.1 and v2.3): journal.schema.calib_eligibility."""
    from journal import schema
    return [r for r in rows if schema.calib_eligibility(r)[0]]


def late_approval(rows: Iterable[TradeRow]) -> list[TradeRow]:
    """Mandate v2.3: rows approved after the desk close — scored in their own bucket, never in the pass condition."""
    from journal import schema
    return [r for r in rows if schema.calib_eligibility(r)[1] == "approved_after_window"]


# --- the baseline b (Mandate v2.1 Criterion 2) ---------------------------------------------------------------
# B1 conditional where committed: stage B1's frozen table (81fa9c7), b per asset x weekend flag under the live flip
# rule (T = -1) and live k, for rows entered under the rules B1 measured — a band row, T = +1 at entry, h = 10.
# Every other row is scored against its unconditional (driftless closed-form, C14) p_win_baseline, labelled so.
B1_COMMIT = "81fa9c7"
B1_TABLE = Path(__file__).resolve().parents[1] / "data" / "reports" / "stage_b1" / "b_table.csv"
BASELINE_B1 = "B1 conditional"
BASELINE_DRIFTLESS = "unconditional (driftless)"
_B1_CACHE: dict = {}


def b1_table(path: Path = B1_TABLE) -> dict[tuple[str, bool], float]:
    """{(asset, weekend): b} from the frozen B1 table, flip_rule minus1, k live. Empty when the file is absent."""
    path = Path(path)
    if path in _B1_CACHE:
        return _B1_CACHE[path]
    out: dict[tuple[str, bool], float] = {}
    if path.exists():
        with path.open(newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("flip_rule") == "minus1" and r.get("k") == "live" and r.get("asset") in schema.ASSETS:
                    out[(r["asset"], r["weekend"].strip().lower() == "true")] = float(r["b"])
    _B1_CACHE[path] = out
    return out


def row_baseline(r: TradeRow, table: dict | None = None) -> tuple[float | None, str | None]:
    """(b, label) for scoring row r: the B1 conditional b where committed for the row's rules, else the row's own
    unconditional p_win_baseline. (None, None) when the row has neither (pre-C14)."""
    table = b1_table() if table is None else table
    if (r.target_type == "band" and int(r.engine_T or 0) == 1 and int(r.horizon_days or 0) == 10
            and (r.asset, bool(r.weekend_flag)) in table):
        return table[(r.asset, bool(r.weekend_flag))], BASELINE_B1
    if r.p_win_baseline is not None:
        return r.p_win_baseline, BASELINE_DRIFTLESS
    return None, None


def baseline_counts(rows: Iterable[TradeRow]) -> dict[str, int]:
    """How many rows are scored against each baseline — printed beside every BSS."""
    out = {BASELINE_B1: 0, BASELINE_DRIFTLESS: 0}
    for r in rows:
        _b, kind = row_baseline(r)
        if kind:
            out[kind] += 1
    return out


def won(r: TradeRow) -> int:
    """Outcome the p_win forecast was about: target reached before stop."""
    return 1 if r.exit_reason in ("target", "trail") else 0


def brier(rows: list[TradeRow]) -> float | None:
    if not rows:
        return None
    return mean((r.ex_ante_p_win - won(r)) ** 2 for r in rows)


def brier_baseline(rows: list[TradeRow]) -> float | None:
    """The score of the BASELINE FORECASTER: the one that states each row's baseline b (row_baseline: B1 conditional
    where committed, else the row's unconditional driftless p_win_baseline). Rows without a baseline (pre-C14) are
    skipped — they cannot be scored against a forecast that did not exist when they were written."""
    scored = [(row_baseline(r)[0], r) for r in rows]
    scored = [(b, r) for b, r in scored if b is not None]
    if not scored:
        return None
    return mean((b - won(r)) ** 2 for b, r in scored)


def bss(rows: list[TradeRow]) -> float | None:
    """Brier skill score against the baseline forecaster: 1 − Brier / Brier_baseline, on the rows that have a
    baseline. 0 = no skill over stating the driftless base rate; > 0 = skill; < 0 = worse than the baseline.
    Mandate v2.1 Criterion 2 is BSS > 0 over >= 60 closed trades (a raw Brier bar passed with no skill: since C14
    the base rate is ~0.30, and a constant 0.30 forecast scores ~0.21)."""
    scored = [r for r in rows if row_baseline(r)[0] is not None]
    if not scored:
        return None
    base = brier_baseline(scored)
    if not base:                                   # a perfect baseline (0.0) leaves no room to show skill
        return None
    return 1.0 - brier(scored) / base


BOOT_BLOCK_DAYS = 10       # Mandate v2.1 Criterion 2 pass condition: block length 10 decision days,
BOOT_RESAMPLES = 10_000    # 10,000 resamples, blocks drawn by entry date
BOOT_MIN_N = 10            # the tear sheet prints the interval from 10 scored rows (MacK, 10 Oct 2026)


def entry_day(r: TradeRow) -> str:
    """The row's entry date for the date-block bootstrap: its decision day, else its fill date."""
    return schema.decision_day_of(r) or (r.ts_fill_utc or "")[:10]


def bss_bootstrap(rows: list[TradeRow], block_days: int = BOOT_BLOCK_DAYS, n_resamples: int = BOOT_RESAMPLES,
                  seed: int = 0) -> dict | None:
    """Mandate v2.1 Criterion 2's date-block bootstrap of BSS: the window from the first to the last entry date is cut
    into consecutive blocks of `block_days` calendar days (the desk runs seven days, so decision days are calendar
    days); blocks holding at least one row are resampled with replacement, as many as there are, and BSS is computed
    on the pooled rows of each resample. Returns {n, n_dates, p5, p95, point} over the rows with a baseline, or None
    when there are none. A resample whose baseline Brier is 0 is skipped. Seeded: the same rows give the same
    interval."""
    import datetime as _dt
    import random
    scored = [r for r in rows if row_baseline(r)[0] is not None and entry_day(r)]
    if not scored:
        return None
    days = sorted({entry_day(r) for r in scored})
    first = _dt.date.fromisoformat(days[0])
    blocks: dict[int, list[TradeRow]] = {}
    for r in scored:
        blocks.setdefault((_dt.date.fromisoformat(entry_day(r)) - first).days // block_days, []).append(r)
    groups = list(blocks.values())
    rng = random.Random(seed)
    stats = []
    for _ in range(n_resamples):
        pick = [r for _k in range(len(groups)) for r in rng.choice(groups)]
        b = bss(pick)
        if b is not None:
            stats.append(b)
    stats.sort()
    q = lambda p: stats[min(len(stats) - 1, max(0, int(round(p * (len(stats) - 1)))))] if stats else None  # noqa
    return {"n": len(scored), "n_dates": len(days), "n_blocks": len(groups), "p5": q(0.05), "p95": q(0.95),
            "point": bss(scored)}


# --- Mandate v2.1 Criterion 2: window and verdict -------------------------------------------------------------
WINDOW_START = "2026-09-16"
WINDOW_END = "2027-09-15"
WINDOW_N = 60
PASS, INCONCLUSIVE = "PASS", "INCONCLUSIVE"        # the only verdict words Mandate v2.1 Criterion 2 defines


def verdict(point: float | None, p5: float | None) -> str | None:
    """Mandate v2.1 Criterion 2, as written: pass = the bootstrap 5th percentile above zero; a point estimate above
    zero with a 5th percentile at or below zero is INCONCLUSIVE, not a pass. Where the mandate is silent (no
    interval, or a point at or below zero) there is no label: None, and the caller prints the number and n only
    (MacK, 14 Oct 2026 — no invented verdict words)."""
    if point is None or p5 is None:
        return None
    if p5 > 0:
        return PASS
    if point > 0:
        return INCONCLUSIVE
    return None


def criterion2_window(rows: Iterable[TradeRow]) -> list[TradeRow]:
    """The evaluation window: closed calibration-eligible rows entered on/after 16 Sep 2026 and closed on/before
    15 Sep 2027, in exit order, cut at the 60th. Not extended to reach a count."""
    cand = [r for r in eligible(closed(rows))
            if entry_day(r) >= WINDOW_START and (r.ts_exit_utc or "")[:10] <= WINDOW_END]
    return sorted(cand, key=lambda r: r.ts_exit_utc)[:WINDOW_N]


def criterion2(rows: Iterable[TradeRow], today: str) -> dict:
    """Everything the Criterion 2 line prints: the window's n, point BSS, bootstrap interval, verdict (interim while
    the window is open), the baseline mix, and the rows excluded — calib_eligible=false counted on its own."""
    rows = list(rows)
    win = criterion2_window(rows)
    is_open = len(win) < WINDOW_N and today <= WINDOW_END
    bt = bss_bootstrap(win) if sum(1 for r in win if row_baseline(r)[0] is not None) >= BOOT_MIN_N else None
    point = bss(win)
    in_range = [r for r in closed(rows) if entry_day(r) >= WINDOW_START and (r.ts_exit_utc or "")[:10] <= WINDOW_END]
    excluded = [(r, schema.calib_eligibility(r)[1]) for r in in_range if not schema.calib_eligibility(r)[0]]
    tagged = [r for r, _w in excluded if schema.CALIB_INELIGIBLE_TAG in (r.notes or "")]
    return {"n": len(win), "open": is_open, "point": point, "boot": bt,
            "verdict": verdict(point, bt["p5"] if bt else None), "baselines": baseline_counts(win),
            "n_excluded": len(excluded), "n_calib_eligible_false": len(tagged),
            "excluded": [(r.trade_id, why) for r, why in excluded]}


def bss_pairs(forecasts, baselines, outcomes) -> float | None:
    """BSS = 1 − BS(p)/BS(b) over (p, b, y) triples — the same score as `bss`, for rows that are not TradeRows
    (the replayed rejected drafts, Mandate v2.1 Criterion 2 (c)). Triples with no baseline are skipped."""
    trip = [(p, b, y) for p, b, y in zip(forecasts, baselines, outcomes) if b is not None]
    if not trip:
        return None
    bs_b = mean((b - y) ** 2 for _p, b, y in trip)
    if not bs_b:
        return None
    return 1.0 - mean((p - y) ** 2 for p, _b, y in trip) / bs_b


@dataclass
class Bucket:
    lo: float
    hi: float
    n: int
    mean_forecast: float | None
    realized: float | None
    mean_edge: float | None = None        # v1.9 C14: mean p_win_edge (p_win − driftless baseline); rows with an edge only


def hit_rate_by_p(rows: list[TradeRow]) -> list[Bucket]:
    out = []
    for lo, hi in P_BUCKETS:
        rs = [r for r in rows if lo <= r.ex_ante_p_win < hi]
        edges = [r.p_win_edge for r in rs if r.p_win_edge is not None]
        out.append(Bucket(lo, hi, len(rs),
                          mean(r.ex_ante_p_win for r in rs) if rs else None,
                          mean(won(r) for r in rs) if rs else None,
                          mean(edges) if edges else None))
    return out


def realized_R_by_ex_ante(rows: list[TradeRow]) -> list[Bucket]:
    out = []
    for lo, hi in R_BUCKETS:
        rs = [r for r in rows if r.ex_ante_R is not None and lo <= r.ex_ante_R < hi]   # time rows: R n/a
        out.append(Bucket(lo, hi, len(rs),
                          mean(r.ex_ante_R for r in rs) if rs else None,
                          mean(r.realized_R for r in rs) if rs else None))
    return out


def by_thesis_type(rows: list[TradeRow]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for t in sorted({r.thesis_type for r in rows}):
        rs = [r for r in rows if r.thesis_type == t]
        out[t] = {"n": len(rs),
                  "mean_realized_R": mean(r.realized_R for r in rs),
                  "hit_rate": mean(won(r) for r in rs),
                  "brier": brier(rs)}
    return out


def origin(r: TradeRow) -> str:
    """Whether the trade's §9 thesis fields came from the model or from MacK, read from the Phase-2
    provenance tag in `notes` ("prov:field=model,field=edited,..."). "model" only if EVERY tagged
    field is model; "edited/mack" if any was edited or supplied by MacK; "unknown" if untagged
    (e.g. a hand-written row, or a pre-Phase-2 trade)."""
    marker = "prov:"
    if marker not in (r.notes or ""):
        return "unknown"
    tags = r.notes.split(marker, 1)[1]
    vals = [kv.split("=", 1)[1].strip() for kv in tags.split(",") if "=" in kv]
    vals = [v for v in vals if v]
    if not vals:
        return "unknown"
    return "model" if all(v == "model" for v in vals) else "edited/mack"


def vendor_seen(r: TradeRow) -> str:
    """"true"/"false" from the Phase 2.1 `vendor_seen_at_draft=` tag in `notes` (whether the model saw
    the vendor report when it drafted); "unknown" if untagged."""
    marker = "vendor_seen_at_draft="
    if marker not in (r.notes or ""):
        return "unknown"
    return r.notes.split(marker, 1)[1].split(";", 1)[0].strip().lower() or "unknown"


def by_origin(rows: list[TradeRow], split_vendor: bool = False) -> dict[str, dict]:
    """Brier and mean realized R split by thesis origin (model vs edited/mack). Same shape as
    by_thesis_type. After 40 closed trades this says whether the model's judgement or MacK's edits
    carry the calibration (Phase 2, task 3). With split_vendor=True each origin is further split by
    whether the model saw the vendor report at draft time: keys "model|vendor_seen=false" etc."""
    key = (lambda r: f"{origin(r)}|vendor_seen={vendor_seen(r)}") if split_vendor else origin
    out: dict[str, dict] = {}
    for o in sorted({key(r) for r in rows}):
        rs = [r for r in rows if key(r) == o]
        out[o] = {"n": len(rs),
                  "mean_realized_R": mean(r.realized_R for r in rs),
                  "hit_rate": mean(won(r) for r in rs),
                  "brier": brier(rs),
                  "bss": bss(rs),
                  "n_with_baseline": sum(1 for r in rs if row_baseline(r)[0] is not None)}
    return out


@dataclass
class ReviewResult:
    n_trailing: int
    brier: float | None
    high_R_mean_realized: float | None
    stops_widened: int
    rows_missing_fields: int
    discretionary_unexplained: int
    halve: bool
    reasons: list[str]


def review_trigger(all_rows: list[TradeRow], block: list[TradeRow]) -> ReviewResult:
    """C3: evaluate at the end of a 20-trade block.
    `block` = the last 20 rows; `all_rows` = everything, for the trailing-40 stats."""
    cl = closed(all_rows)
    trailing = cl[-TRIGGER_WINDOW:]
    reasons: list[str] = []

    b = brier(trailing) if len(trailing) >= TRIGGER_WINDOW else None
    if b is not None and b > BRIER_TRIGGER:
        reasons.append(f"Brier {b:.3f} > {BRIER_TRIGGER}")

    high = [r for r in trailing if r.ex_ante_R is not None and r.ex_ante_R >= 2.0]
    hr = mean(r.realized_R for r in high) if high else None
    if len(trailing) >= TRIGGER_WINDOW and hr is not None and hr < HIGH_R_MIN_REALIZED:
        reasons.append(f"ex-ante R>=2 bucket realized {hr:.2f} < {HIGH_R_MIN_REALIZED}")

    widened = sum(r.stop_widened for r in block)
    if widened > 2:
        reasons.append(f"{widened} stops widened")

    missing = sum(1 for r in block if not (r.thesis and r.thesis_type and r.horizon_days
                                           and (r.ex_ante_R or r.target_type == "time")
                                           and r.ex_ante_p_win
                                           and (r.invalidation or not schema.invalidation_applies(r))))
    if missing > 2:
        reasons.append(f"{missing} rows missing §9 fields")

    unexplained = sum(1 for r in block if r.exit_reason == "discretionary" and not r.notes.strip())
    if unexplained > 2:
        reasons.append(f"{unexplained} discretionary exits unexplained")

    return ReviewResult(len(trailing), b, hr, widened, missing, unexplained,
                        halve=bool(reasons), reasons=reasons)


# --- v2.0 §9: the `rejected` cohort ------------------------------------------------------------------------

REJECTED_CSV = "rejected_drafts.csv"           # beside trades.csv in journal/
# A draft placed on the venue without agent.approve was not rejected: it is a §11 #1 breach (breaches.csv), so its
# line keeps this reason and it is counted apart, never scored in the cohort (4 Oct 2026); since 10 Oct agent.veto_sim replays it in its own placed_without_approve line.
PLACED_WITHOUT_APPROVE = "placed_without_approve"


@dataclass
class RejectedDraft:
    """A draft that was never opened as a row. `entry_touched`/`won` are filled in once the outcome is
    observable: entry_touched = the entry level traded within h decision days of the draft's day; won = the
    target was reached before the stop in that window. Both stay None until a price resolver settles them."""
    day: str
    draft_id: str
    asset: str
    horizon_days: int
    entry_planned: float
    stop: float
    target: float
    ex_ante_p_win: float
    p_win_baseline: float | None = None
    reason: str = ""                 # why it was not taken: the drop message, `not_approved`, or PLACED_WITHOUT_APPROVE
    entry_touched: bool | None = None
    won: bool | None = None

    @property
    def observable(self) -> bool:
        return bool(self.entry_touched) and self.won is not None


REJECTED_COLUMNS = [f.name for f in _fields(RejectedDraft)]


def _b(v):
    return None if v in ("", None) else str(v).strip().lower() in ("1", "true", "yes")


def read_rejected(path: Path) -> list[RejectedDraft]:
    path = Path(path)
    if not path.exists():
        return []
    out = []
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh):
            out.append(RejectedDraft(
                day=r["day"], draft_id=r["draft_id"], asset=r["asset"], horizon_days=int(r["horizon_days"] or 0),
                entry_planned=float(r["entry_planned"] or 0), stop=float(r["stop"] or 0),
                target=float(r["target"] or 0), ex_ante_p_win=float(r["ex_ante_p_win"] or 0),
                p_win_baseline=float(r["p_win_baseline"]) if r.get("p_win_baseline") else None,
                reason=r.get("reason", ""), entry_touched=_b(r.get("entry_touched")), won=_b(r.get("won"))))
    return out


def write_rejected(path: Path, rows: list[RejectedDraft]) -> None:
    from . import csvio
    csvio.atomic_write(Path(path), REJECTED_COLUMNS,
                       [{k: ("" if v is None else v) for k, v in asdict(r).items()} for r in rows])


def append_rejected(path: Path, new: list[RejectedDraft]) -> list[RejectedDraft]:
    """Append the drafts not already recorded (by day + draft_id). Idempotent, so a re-run adds nothing."""
    rows = read_rejected(path)
    have = {(r.day, r.draft_id) for r in rows}
    added = [r for r in new if (r.day, r.draft_id) not in have]
    if added:
        write_rejected(path, rows + added)
    return added


def settle_rejected(rows: list[RejectedDraft], outcome_fn: Callable[[RejectedDraft], tuple]) -> int:
    """Fill in entry_touched/won for the rows that have neither, using `outcome_fn(draft) -> (touched, won)`;
    it returns (None, None) when the window is not over or the prices are not there. Returns the number
    settled. The resolver is injected: this module reads no price data."""
    n = 0
    for r in rows:
        if r.entry_touched is not None:
            continue
        touched, won = outcome_fn(r)
        if touched is None:
            continue
        r.entry_touched, r.won = bool(touched), (None if won is None else bool(won))
        n += 1
    return n


def rejected_cohort(rows: list[RejectedDraft]) -> dict:
    """The cohort's numbers: how many were rejected, how many became observable, and the model's calibration on
    those. Brier here is over the model's stated p_win against target-before-stop, the same outcome `won()`
    scores for a closed trade — so the two cohorts are comparable and still reported apart. A draft placed without
    approve is a breach, not a rejection: counted as n_placed_without_approve and left out of everything else."""
    breach = [r for r in rows if r.reason == PLACED_WITHOUT_APPROVE]
    rows = [r for r in rows if r.reason != PLACED_WITHOUT_APPROVE]
    obs = [r for r in rows if r.observable]
    out = {"n_rejected": len(rows), "n_placed_without_approve": len(breach), "n_entry_touched": sum(1 for r in rows if r.entry_touched),
           "n_observable": len(obs), "n_unsettled": sum(1 for r in rows if r.entry_touched is None),
           "mean_p_win": mean(r.ex_ante_p_win for r in obs) if obs else None,
           "hit_rate": mean(1.0 if r.won else 0.0 for r in obs) if obs else None,
           "brier": mean((r.ex_ante_p_win - (1 if r.won else 0)) ** 2 for r in obs) if obs else None}
    base = [r for r in obs if r.p_win_baseline is not None]
    out["brier_baseline"] = (mean((r.p_win_baseline - (1 if r.won else 0)) ** 2 for r in base) if base else None)
    return out


def unapproved(draft_rows: list[dict], journal_rows: list[TradeRow]) -> list[dict]:
    """The day's drafts that never became a journal row — rejected at the desk (v2.0 §9). Matched on the
    `draft_id=` tag the approved row carries in its notes."""
    taken = set()
    for r in journal_rows:
        for part in (r.notes or "").split(";"):
            if part.startswith("draft_id="):
                taken.add(part.split("=", 1)[1].strip())
    return [d for d in draft_rows if str(d.get("draft_id", "")).strip() not in taken]


def report(rows: list[TradeRow], rejected: list[RejectedDraft] | None = None) -> str:
    cl = closed(rows)
    with_base = sum(1 for r in cl if r.p_win_baseline is not None)
    lines = [f"closed trades: {len(cl)}", f"Brier: {brier(cl)}",
             f"Brier (baseline forecaster): {brier_baseline(cl)}",
             f"BSS (mandate v2.1 Criterion 2: > 0 over >= 60 trades): {bss(cl)}"
             f"  [on {with_base} of {len(cl)} rows with a C14 baseline]"]
    lines.append("hit rate by ex-ante p_win:")
    for b in hit_rate_by_p(cl):
        lines.append(f"  [{b.lo:.2f},{b.hi:.2f}) n={b.n} forecast={b.mean_forecast} realized={b.realized}")
    lines.append("realized R by ex-ante R:")
    for b in realized_R_by_ex_ante(cl):
        lines.append(f"  [{b.lo:.1f},{b.hi:.1f}) n={b.n} ex_ante={b.mean_forecast} realized={b.realized}")
    lines.append("by thesis type:")
    for k, v in by_thesis_type(cl).items():
        lines.append(f"  {k}: {v}")
    lines.append("by origin (model vs edited/mack):")
    for k, v in by_origin(cl).items():
        lines.append(f"  {k}: {v}")
    if rejected is not None:
        c = rejected_cohort(rejected)
        lines.append("rejected cohort (v2.0 §9 — drafts the desk did not take; NOT in the promotion count):")
        lines.append(f"  rejected={c['n_rejected']} entry touched={c['n_entry_touched']} "
                     f"scored={c['n_observable']} not yet settled={c['n_unsettled']}")
        lines.append(f"  model p_win={c['mean_p_win']} realized={c['hit_rate']} "
                     f"Brier={c['brier']} (baseline {c['brier_baseline']})")
        lines.append(f"  placed without approve (breach bucket, §11 #1; not in the cohort): "
                     f"{c['n_placed_without_approve']}")
    return "\n".join(lines)
