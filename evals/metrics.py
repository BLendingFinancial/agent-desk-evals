"""The ONE metrics implementation (CLAUDE.md rule 6).

Shared by the backtest and the live journal, so a live Sharpe and a tested
Sharpe are the same arithmetic. Nothing else in the repo computes Sharpe,
Sortino, Calmar, profit factor, max drawdown, win rate or R-multiples.

Conventions
- Returns are simple per-period returns (equity_t / equity_{t-1} - 1).
- Annualization is explicit: every annualized metric takes periods_per_year
  with no default. The book is marked once per decision day, every calendar
  day, so its equity series uses 365; an S&P 500 daily series uses 252. Do not
  compare the two without resampling to a common calendar first.
- Standard deviations use ddof = 1.
- Drawdowns are fractions <= 0 (-0.14 is a 14% drawdown).
- A trade with P&L exactly 0 is not a win and not a loss for profit factor;
  it counts in the win-rate denominator as a non-win.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


def _clean(x, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if not np.isfinite(a).all():
        raise ValueError(f"{name} contains NaN or inf; drop or fix those rows explicitly")
    return a


def _ppy(periods_per_year) -> float:
    if not (isinstance(periods_per_year, (int, float)) and periods_per_year > 0):
        raise ValueError(f"periods_per_year must be a positive number, got {periods_per_year!r}")
    return float(periods_per_year)


def returns_from_equity(equity: pd.Series) -> pd.Series:
    e = pd.Series(equity, dtype=float)
    _clean(e.to_numpy(), "equity")
    if (e <= 0).any():
        raise ValueError("equity must be positive")
    return e.pct_change().iloc[1:]


def flow_adjusted_equity(equity: pd.Series, flows: pd.Series | None = None) -> pd.Series:
    """Time-weighted equity: equity[0] × Π(1 + r_t), r_t = (equity_t − flow_t) / equity_{t−1} − 1.

    `flows` is the external flow (deposit +, withdrawal −) inside each mark, in equity's units, indexed like
    `equity`: a flow between marks t−1 and t is already in equity_t. A flow at the first mark predates the
    series and is ignored. With no flows the result is `equity` itself. Feed this, not raw equity, to every
    return, drawdown and ratio above when the account has external flows: a withdrawal is not a loss and a
    deposit is not a gain."""
    e = pd.Series(equity, dtype=float)
    _clean(e.to_numpy(), "equity")
    if (e <= 0).any():
        raise ValueError("equity must be positive")
    if len(e) < 2:
        return e.copy()
    f = pd.Series(0.0, index=e.index) if flows is None else \
        pd.Series(flows, dtype=float).reindex(e.index).fillna(0.0)
    r = (e - f) / e.shift(1) - 1.0
    out = e.iloc[0] * (1.0 + r.iloc[1:]).cumprod()
    return pd.concat([e.iloc[:1], out])


def sharpe(returns, *, periods_per_year, rf_per_period: float = 0.0) -> float:
    """mean(r - rf) / std(r - rf, ddof=1) * sqrt(periods_per_year)."""
    r = _clean(returns, "returns") - rf_per_period
    if len(r) < 2:
        return float("nan")
    sd = r.std(ddof=1)
    return float("nan") if sd == 0 else float(r.mean() / sd * math.sqrt(_ppy(periods_per_year)))


def sortino(returns, *, periods_per_year, target_per_period: float = 0.0) -> float:
    """mean(r - t) / downside deviation * sqrt(periods_per_year).

    Downside deviation = sqrt(mean(min(r - t, 0)^2)) over ALL periods (not just
    the losing ones), the usual lower-partial-moment definition.
    """
    r = _clean(returns, "returns") - target_per_period
    if len(r) < 1:
        return float("nan")
    dd = math.sqrt(np.mean(np.minimum(r, 0.0) ** 2))
    if dd == 0:
        return float("inf") if r.mean() > 0 else float("nan")
    return float(r.mean() / dd * math.sqrt(_ppy(periods_per_year)))


def drawdown_series(equity: pd.Series) -> pd.Series:
    e = pd.Series(equity, dtype=float)
    _clean(e.to_numpy(), "equity")
    return e / e.cummax() - 1.0


def max_drawdown(equity: pd.Series) -> dict:
    """Deepest peak-to-trough fall. Returns depth (<= 0), peak, trough, recovery
    (first label at or above the old peak after the trough, or None), and the
    number of periods from peak to recovery (or to the end if unrecovered)."""
    e = pd.Series(equity, dtype=float)
    dd = drawdown_series(e)
    if len(e) == 0:
        raise ValueError("empty equity series")
    trough_pos = int(np.argmin(dd.to_numpy()))
    depth = float(dd.iloc[trough_pos])
    if depth == 0:
        return {"max_drawdown": 0.0, "peak": None, "trough": None, "recovery": None, "duration_periods": 0}
    peak_pos = int(np.argmax(e.to_numpy()[:trough_pos + 1]))
    after = e.iloc[trough_pos:]
    rec = after[after >= e.iloc[peak_pos]]
    rec_pos = None if rec.empty else e.index.get_loc(rec.index[0])
    return {"max_drawdown": depth, "peak": e.index[peak_pos], "trough": e.index[trough_pos],
            "recovery": None if rec_pos is None else e.index[rec_pos],
            "duration_periods": (rec_pos if rec_pos is not None else len(e) - 1) - peak_pos}


def cagr(equity: pd.Series, *, periods_per_year) -> float:
    """(end / start) ** (periods_per_year / (n - 1)) - 1, n = number of marks."""
    e = _clean(pd.Series(equity, dtype=float).to_numpy(), "equity")
    if len(e) < 2 or e[0] <= 0 or e[-1] <= 0:
        return float("nan")
    return float((e[-1] / e[0]) ** (_ppy(periods_per_year) / (len(e) - 1)) - 1.0)


def calmar(equity: pd.Series, *, periods_per_year) -> float:
    """CAGR / |max drawdown| over the same equity series."""
    depth = max_drawdown(equity)["max_drawdown"]
    g = cagr(equity, periods_per_year=periods_per_year)
    return float("nan") if depth == 0 else float(g / abs(depth))


def profit_factor(trade_pnl) -> float:
    """sum of winning P&L / |sum of losing P&L|. inf if wins and no losses; NaN if no trades or no wins/losses."""
    p = _clean(trade_pnl, "trade_pnl")
    wins, losses = p[p > 0].sum(), p[p < 0].sum()
    if len(p) == 0 or (wins == 0 and losses == 0):
        return float("nan")
    return float("inf") if losses == 0 else float(wins / abs(losses))


def win_rate(trade_pnl) -> float:
    p = _clean(trade_pnl, "trade_pnl")
    return float("nan") if len(p) == 0 else float((p > 0).mean())


def r_multiples(trade_pnl, initial_risk) -> np.ndarray:
    """P&L divided by the risk taken at entry (distance to the initial stop x size), per trade."""
    p, r = _clean(trade_pnl, "trade_pnl"), _clean(initial_risk, "initial_risk")
    if p.shape != r.shape:
        raise ValueError("trade_pnl and initial_risk must have the same length")
    if (r <= 0).any():
        raise ValueError("initial_risk must be > 0 for every trade")
    return p / r


def summary(equity: pd.Series, trade_pnl, initial_risk, *, periods_per_year) -> dict:
    """Every mandate metric from one equity series and one trade list."""
    rets = returns_from_equity(equity)
    rm = r_multiples(trade_pnl, initial_risk) if len(np.asarray(trade_pnl)) else np.array([])
    mdd = max_drawdown(equity)
    return {
        "periods": int(len(equity)), "periods_per_year": _ppy(periods_per_year),
        "total_return": float(equity.iloc[-1] / equity.iloc[0] - 1.0),
        "cagr": cagr(equity, periods_per_year=periods_per_year),
        "sharpe": sharpe(rets, periods_per_year=periods_per_year),
        "sortino": sortino(rets, periods_per_year=periods_per_year),
        "calmar": calmar(equity, periods_per_year=periods_per_year),
        "max_drawdown": mdd["max_drawdown"], "max_drawdown_peak": mdd["peak"], "max_drawdown_trough": mdd["trough"],
        "n_trades": int(len(np.asarray(trade_pnl))),
        "profit_factor": profit_factor(trade_pnl) if len(np.asarray(trade_pnl)) else float("nan"),
        "win_rate": win_rate(trade_pnl) if len(np.asarray(trade_pnl)) else float("nan"),
        "mean_r": float(rm.mean()) if len(rm) else float("nan"),
        "median_r": float(np.median(rm)) if len(rm) else float("nan"),
    }
