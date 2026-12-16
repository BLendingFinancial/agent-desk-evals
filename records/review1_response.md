# Response to external review 1 — 21 Sep 2026 (MacK, with advisor)

Fourteen findings become nine rule changes, two pre-registered stages, five code tasks and two rejections. Nothing loosens.

| Finding | Disposition | Where it lands |
| --- | --- | --- |
| F2 free-text invalidation | Removed for new rows | Playbook v2.1, exit precedence |
| F12 stop "may be tightened"; p_win free | Stops frozen at fill; p_win on a declared grid | Playbook v2.1 |
| F13 alt cap undefined without a BTC row | Defined | Playbook v2.1 |
| F5 time-stop and trend-flip are human actions at unspecified prices | Committed procedures with a chase band and logged slippage | Playbook v2.1; code |
| F6 stops are not a hard bound | Gap bound stated; SL order type verified | Mandate v2.1 Criterion 3; Playbook v2.1 |
| F7 typed equity | Venue-sourced equity; drafts refuse on drift | Playbook v2.1; code |
| F3 optional stopping on n | Evaluation window frozen | Mandate v2.1 Criterion 2 |
| F10 correlated rows | Date-block bootstrap; pass = 5th percentile > 0 | Mandate v2.1 Criterion 2 |
| F9 unconditional baseline | Conditional baseline, engine-estimated, frozen | Mandate v2.1; stage B1 |
| F1 rejected drafts unscored | Simulator, reported separately | Mandate v2.1; code |
| F4 single binary score | Three-way and realized-R scores reported, not scored | Mandate v2.1 |
| F11 live k is not the 2g cell | Stage 2g-k; switch or declare | Stage 2g-k |
| Q11 look-ahead proofs | Three tests | Code |
| Q7 lambda on stops | Stage candidate, October | Not in v2.1 |
| F9 "+0.07 mechanical E[R]" | Rejected: for a driftless martingale with a bounded stopping time, optional stopping gives E[P&L] = 0 under any exit rule; time-stopped paths do not mark at zero, their negative conditional mean cancels the barrier asymmetry | Recorded here |
| F14 C12b couples p_win to the floor | Rejected: coupling is deliberate; inflating p_win to clear the floor is paid for in BSS. The selection-bias component of the research mean R moves to a holdout mean when one exists | Recorded here |
| F8 open stops not rescaled on weekends | Half accepted: stops are already frozen at fill (the proposed fix). The residual point, lambda fitted on 1-day containment but applied to a 10-day stop, is the Q7 stage | Stage candidate |

With the bootstrap pass rule and N_eff near 1.2, a twelve-month record with modest skill will most likely end inconclusive rather than pass. Accepted; the record's claim becomes the interval, not the verdict.
