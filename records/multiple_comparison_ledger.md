# Multiple-comparison ledger

Every pre-registered test that is judged gets a line here, pass or fail, with its comparator, bar and outcome. A
result is read against the number of tests run on the same question, not alone. Started 17 Oct 2026 (playbook v2.1i,
draft) with Stage R0 and its variants.

**Not yet entered:** the earlier stages (2b, 2d, 2e, 2f, the 2g grid and walk-forward, 2g-x, 2g-f, 2g-k, 2g-k2, 2g-w2,
2g-x2, B1, E1). Until they are added, this ledger undercounts the tests run on the research window.

Conventions: test folds are the 2g-b folds 2–10 under (i) unless named. "Paired SE" is the date-block bootstrap SE of
the difference on the same 10-day blocks (10,000 resamples, seed 0). A one-sided one-SE bar has a false-pass rate of
about 16% per test under no effect.

## Family F1 — Stage R0 and its variants: "does a rule change beat cell 0 on the test folds?"

Research window 2021-01-01 … 2025-08-31; pre-registration `docs/stage2gk_B1_preregistration.md` §8.

### Decision tests (a pass makes the variant a candidate for a §14 entry)

| # | date | test | comparator | bar | value | outcome | prereg | results |
|---|---|---|---|---|---|---|---|---|
| F1.1 | 2026-10-17 | R0-T13: trend-extended time stop | R0 test (i) | diff > +1 paired SE, DD inside −15% | −0.198 ± 0.159 | fail | 6b5c5f7 | 7f4cd28 |
| F1.2 | 2026-10-17 | R0-U2: BTC and ETH only | R0 test (i) | same | −0.276 ± 0.200 | fail | 38cbde2, 1cdf91c | 6cbabf5 |
| F1.3 | 2026-10-17 | R0-5a: BTC 200-day filter on entries | R0 test (i) | same | +0.076 ± 0.153 | fail | 38cbde2, 1cdf91c | 1710d3e, 535f997 |
| F1.4 | 2026-10-17 | R0-E5: day-5 cut at −0.25R | R0 test (i) | same | −0.088 ± 0.179 | fail | 38cbde2, 1cdf91c | 7bf44fc |
| F1.5 | 2026-10-17 | R0-TF1: entry at the mark on the T turn | R0 test (i) | same | −0.459 ± 0.700 | fail | 38cbde2, 1cdf91c | d6b8349 |
| F1.6 | 2026-10-17 | R0-KQ: quarterly k refit | R0 fixed-k, post-warm-up asset-quarters | same | +0.215 ± 0.125 | **pass** | 38cbde2, 1cdf91c | 64eda65 |

- **Family count:** 6 decision tests, 1 pass. Under no effect in any of them, P(at least one pass) ≈ 1 − 0.84⁶ ≈ 65%
  (≈ 58% over the five R0-V variants alone, the figure in playbook v2.1i).
- **F1.6 context:** against R0's own per-fold refit, (i), KQ is −0.022 ± 0.129. The finding is fixed-k decay, not
  quarterly superiority (`docs/notes/stageR0V_KQ_note.md`).

### Mandate and benchmark tests

| # | date | test | comparator | bar | value | outcome | source |
|---|---|---|---|---|---|---|---|
| F1.7 | 2026-10-17 | Mandate v2.5 research-replay test: R0 test (i) Sharpe exceeds B1's | B1, same folds | R0 > B1 (point) | 0.619 vs 0.892; −0.267 ± 0.490 | fail | 7f4cd28; mandate v2.6 |
| F1.8 | 2026-10-17 | B2 Sharpe within one SE of B1 | B1, test folds | \|diff\| ≤ paired SE | −0.329 ± 0.347 | pass | 5e29b25 |
| F1.9 | 2026-10-17 | B2 max drawdown inside −15% | mandate limit | > −15% | −8.90% | pass | 5e29b25 |

### Prediction checks (calibration of the forecaster; no decision rides on them)

| # | test | value | outcome | results |
|---|---|---|---|---|
| F1.10 | R0 (a) annual return 0–12% | 0.49% | pass | 7f4cd28 |
| F1.11 | R0 (b) max drawdown under 10% | −3.71% | pass | 7f4cd28 |
| F1.12 | R0 (c) Sharpe 0.3–1.2, full sample | 0.265 | fail | 7f4cd28 |
| F1.13 | R0 (d) test-fold Sharpe below full-sample | 0.619 vs 0.265 | fail | 7f4cd28 |
| F1.14 | R0-T0: T = 0 entries mean net R ≤ 0, pooled | −0.053 ± 0.056 | pass | 7f4cd28 |
| F1.15 | R0-T13 (a1) net R per trade higher than R0's | +0.045 vs +0.033 | pass | 7f4cd28 |
| F1.16 | R0-T13 (a2) net R per day held lower than R0's | +0.00445 vs +0.00433 | fail | 7f4cd28 |
| F1.17 | R0-T13 (b) max drawdown larger than R0's | −4.60% vs −3.71% | pass | 7f4cd28 |
| F1.18 | R0-T13 (c) test Sharpe not above R0 by > 1 SE | −0.198 ± 0.159 | pass | 7f4cd28 |
| F1.19 | U2: test Sharpe within one SE of R0 | −0.276 ± 0.200 | fail | 6cbabf5 |
| F1.20 | U2: max drawdown smaller than R0's | −2.88% vs −3.71% | pass | 6cbabf5 |
| F1.21 | U2: trades 70–85% of R0's (revised before the run on R0's own split) | 79.9% | pass | 6cbabf5 |
| F1.22 | 5a: 2022 trades fall by more than half | 0 vs 9 | pass | 535f997 |
| F1.23 | 5a: test Sharpe above R0 by > 1 SE | +0.076 ± 0.153 | fail | 535f997 |
| F1.24 | 5a: 2023–24 annual return lower than R0's | 1.90% vs 2.48% | pass | 535f997 |
| F1.25 | E5: profit factor higher than R0's | 1.213 vs 1.154 | pass | 7bf44fc |
| F1.26 | E5: test Sharpe within one SE of R0 | −0.088 ± 0.179 | pass | 7bf44fc |
| F1.27 | TF1: trades fewer than R0's | 59 vs 139 | pass | d6b8349 |
| F1.28 | TF1: test Sharpe within one SE of B1 | −0.726 ± 0.650 | fail | d6b8349 |
| F1.29 | TF1: 2022 worse than R0 | +404 vs −1,217 USD | fail | d6b8349 |
| F1.30 | KQ: test Sharpe above R0 fixed-k by > 1 SE (= F1.6) | +0.215 ± 0.125 | pass | 64eda65 |
| F1.31 | B2: Sharpe within one SE of B1 (= F1.8) | −0.329 ± 0.347 | pass | 5e29b25 |
| F1.32 | B2: max drawdown inside −15% (= F1.9) | −8.90% | pass | 5e29b25 |

Predictions: 23 judged, 16 pass, 7 fail. Lines F1.30–F1.32 repeat decision and benchmark tests, and they count once
in the family count above.

## Family F2 — Stage 5, the range-sized basket on the holdout: "does the range hold, and does the risk stay inside its limits, out of sample?"

Holdout 2025-09-01 … 2026-09-11, scored once on 8 Dec 2026; pre-registration `docs/stage5_preregistration.md` §5,
with amendment A9 for the marks.

### Decision tests (all three pass: the paper month runs at risk level 20; bar 2 fails: nothing goes live; bar 3 or 4 fails: live risk level 10)

| # | date | test | comparator | bar | value | outcome | prereg | results |
|---|---|---|---|---|---|---|---|---|
| F2.1 | 2026-12-08 | H bar 2: share of next-day marks inside the range | the 80% the range is fitted to | 76% to 84% | 80.69% (3,034 of 3,760) | **pass** | 92730cc, e612a9b | a50d0bd |
| F2.2 | 2026-12-08 | H bar 3: realized annual volatility | the level at which the rule's cap acts | at most 25% | 19.6% | **pass** | 92730cc, e612a9b | a50d0bd |
| F2.3 | 2026-12-08 | H bar 4: worst drawdown | one-in-twenty depth over 376 days, research returns resampled with the mean removed | no deeper than −35.0% | −30.7% | **pass** | 92730cc, e612a9b | a50d0bd |

- **Family count:** 3 decision tests, 3 pass. The decision needs all three, so one lucky test cannot carry it. The
  family also cannot show an edge: none of the three tests return. With no edge, bar 4 passes about 95% of the time
  by construction, and bars 2 and 3 do not depend on edge.
- **Not a test:** the holdout return, −15.0% ± 19.4 over 376 days (Sharpe −0.71 ± 1.07). No return bar and no
  benchmark were pre-registered.
- **Selection before the holdout:** the exploratory run of 7 Dec 2026 scored other books on the research window (the
  trend gate, fading the range, three long-short books) and carried this one forward. Its research figures (Sharpe
  1.05 ± 0.49) are a selected result and are not entered as a test. The holdout was scored for this rule only and is
  now spent for it.

### Checks on code and data (a failure stops the stage; no evidence on the rule)

| # | date | check | bar | value | outcome | results |
|---|---|---|---|---|---|---|
| F2.4 | 2026-12-07 | bar 1: R1a reproduces the record; R1b's panel matches it | equity within USD 1.00 every day, containment exact, no mark off by more than 0.1% | USD 0.0000; 13,467 of 17,040; 0 of 102,568 | pass | 075c4ab |
| F2.5 | 2026-12-08 | J1 (a): API against CSV, eight tokens, last research year | every mark within 0.1% | 0 of 2,920 off | pass | 5cb6b51 |
| F2.6 | 2026-12-08 | J1 (b): API against CSV, 43 candidates, 2021-01-01 … 2025-08-31 | 99.9% within 0.1% | 100% of 69,441; worst 0.0236% | pass | 5cb6b51 |
| F2.7 | 2026-12-08 | J2: API against CSV inside the holdout, nine tokens, to 2026-05-23 | every mark within 0.1% | 0 of 2,385 off; worst 0.0008% | pass | a50d0bd |

### Prediction checks (calibration of the forecaster; no decision rides on them)

| # | test | value | outcome | results |
|---|---|---|---|---|
| F2.8 | R1a reproduces, at once or after code fixes only | equity gap USD 0.0000 | pass | 075c4ab |
| F2.9 | R1b lists no mark more than 0.1% away | 0 of 102,568 | pass | 075c4ab |
| F2.10 | R2 within 0.15 Sharpe and 5 points of drawdown of R1 | +0.08; −0.7 point | pass | 075c4ab |
| F2.11 | H: containment 77% to 82% | 80.69% | pass | a50d0bd |
| F2.12 | H: return −22% to −6% | −15.0% | pass | a50d0bd |
| F2.13 | H: worst drawdown −12% to −28% | −30.7% | fail | a50d0bd |
| F2.14 | H: realized volatility 14% to 22% | 19.6% | pass | a50d0bd |
| F2.15 | H: the volatility cap acts in at least one week | 0 of 54 | fail | a50d0bd |
| F2.16 | H: bars 2, 3 and 4 pass (= F2.1 to F2.3) | all three | pass | a50d0bd |
| F2.17 | J1 and J2 pass, no mark off in J1 (a) or in J2 (= F2.5, F2.7) | 0 of 2,920; 0 of 2,385 | pass | 5cb6b51, a50d0bd |

Predictions: 10 judged, 8 pass, 2 fail. Lines F2.16 and F2.17 repeat tests above and count once there.
