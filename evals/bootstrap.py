"""Circular moving-block bootstrap for Stage 1 statistics.

Daily coverage outcomes are not independent: a mis-scaled sigma stays
mis-scaled for weeks, so misses cluster. A plain binomial SE understates the
noise in containment, k*, and quintile spreads. Resampling contiguous blocks
of days keeps that clustering inside each resample.

Block length is a judgment call; BLOCK_DAYS = 20 is roughly one vol-estimator
lookback. Callers can pass another length to check sensitivity.
"""

from __future__ import annotations

import numpy as np

BLOCK_DAYS = 20
N_BOOT = 1000
SEED = 20260912


def block_indices(n: int, block: int = BLOCK_DAYS, n_boot: int = N_BOOT,
                  seed: int = SEED) -> np.ndarray:
    """(n_boot, n) row indices built from circular blocks of `block` consecutive rows."""
    if n < 2 or block < 1:
        raise ValueError("need n >= 2 and block >= 1")
    rng = np.random.default_rng(seed)
    n_blocks = -(-n // block)
    starts = rng.integers(0, n, size=(n_boot, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    return idx.reshape(n_boot, -1)[:, :n]


def kstar(z: np.ndarray, target: float, idx: np.ndarray) -> np.ndarray:
    """k* = inverted-CDF quantile of z = |r| / sigma_h, per resample."""
    return np.quantile(z[idx], target, axis=1, method="inverted_cdf")


def containment(z: np.ndarray, k: float, idx: np.ndarray) -> np.ndarray:
    return (z[idx] <= k).mean(axis=1)


def quintile_spread(sigma: np.ndarray, contained: np.ndarray, idx: np.ndarray,
                    n_q: int = 5) -> np.ndarray:
    """max - min of containment across sigma quintiles, edges recomputed per resample."""
    out = np.empty(idx.shape[0])
    probs = np.linspace(0, 1, n_q + 1)[1:-1]
    for b, row in enumerate(idx):
        s, c = sigma[row], contained[row].astype(float)
        q = np.searchsorted(np.quantile(s, probs), s, side="left")
        means = np.bincount(q, weights=c, minlength=n_q) / np.maximum(np.bincount(q, minlength=n_q), 1)
        out[b] = means.max() - means.min()
    return out
