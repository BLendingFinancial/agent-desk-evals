# Selected commit history

179 of 752 commit subjects from the private repository, 11 Sep to 15 Dec 2026, oldest first.
Kept: research stages, pre-registrations, rule changes, audits and tests.
Left out: automated daily commits, account entries, trade records and one licensed-vendor workstream.
The subjects are unedited.

```text
2026-09-11  Add range engine spec and CLAUDE.md
2026-09-12  Stage 1 coverage outputs, BTC, symmetric bands, N 10-40
2026-09-12  Stage 1 coverage outputs, BTC, extended N 10-120
2026-09-12  Range engine steps 2-5: vol, bands, Stage 1 coverage, multi-asset
2026-09-12  Drop XRP from tier 1; playbook v1.1
2026-09-12  Stage 1 coverage outputs, tier 1 (BTC, ETH, SOL, AVAX)
2026-09-12  Step 7: rules, sizing, backtest engine, shared metrics
2026-09-12  Stage 2 walk-forward: R1 on BTC/ETH/SOL/AVAX (negative result)
2026-09-12  Record R1 Stage 2 failure; freeze fold 11 holdout; S&P 500 CAD benchmark
2026-09-12  Stage 2b pre-registration
2026-09-12  Stage 2b: holdout redefined, research/live access split, H1 and H2 rules
2026-09-12  Stage 2b pre-registration amendment A1 (before any research fold scored)
2026-09-12  Stage 2b H1 research folds: fails section 5, closed
2026-09-12  Stage 2b H2 research folds: fails section 5, closed; R1 reference on 9 folds
2026-09-12  Close Stage 2b; playbook v1.2: DISC entry model on the band risk layer
2026-09-12  Playbook v1.4: section 9 review-trigger wording
2026-09-12  Daily band sheet (live path), playbook v1.5 stop rule, first sheet
2026-09-14  Stage 2e pre-registration: TSMOM + vol target at weekly horizon
2026-09-14  Stage 2e: record commit hash
2026-09-14  Playbook v1.7 change set (C1-C8), Phemex struck
2026-09-15  Playbook v1.7: sqrt-h stop, six DISC fields, calibration trigger, weekend lambda, beta cap, Phemex struck; C1 verified by hand
2026-09-15  Test: allowlist the intentional live export in the research-path guard
2026-09-15  Stage 2e: H8/H0 position logic and weekly rebalance path (tests only, no folds)
2026-09-15  Stage 2e: fill convention +1h (rule 4, matches Stage 2/2b)
2026-09-15  Stage 2e H0 research folds: results and spec §9 log entry (committed before reading)
2026-09-15  Stage 2e H8 research folds: results and spec §9 log entry (committed before reading)
2026-09-15  agent/drafts.py: tolerate a JSON fence and surrounding prose in the model output
2026-09-15  agent/prompts/drafts.md: fence off "systematic", tighten the invalidation rule
2026-09-15  Weekend sigma scalar lambda, fitted per playbook v1.7 C4
2026-09-16  Mandate v2: verifiable twelve-month record; USD cash base; scoring order; EV floor and entry rule; tear sheet spec
2026-09-16  Ratify Mandate v2; CLAUDE.md points to it
2026-09-16  C12 EV floor, C13 entry rule (Mandate v2 §4)
2026-09-16  Stage 2f pre-registration: mechanics calibration of the v1.9 exit stack, descriptive only
2026-09-16  Stage 2f: record hash
2026-09-16  v1.9: C14 targets + baseline p_win, C15 TP at desk, C16 orders legs (merged Phase 2.1)
2026-09-16  Stage 2f: v1.9 exit-stack mechanics simulator, tests and runner (not yet run)
2026-09-16  Stage 2f: research-window results and spec §9 entry, committed before reading
2026-09-17  Phase 2.2 task 5: C12b EV floor on band rows (C12 printed beside it); C13b variance gate
2026-09-17  Phase 2.2 task 8: weekend σ scalar λ applied on Sat/Sun marks; §8 50% weekend notional factor struck
2026-09-17  Phase 2.2 task 7: agent.tearsheet — Mandate v2 Appendix A monthly sheet
2026-09-18  playbook v1.9b: C15b bracketed entries (TP+SL on Half A, OTO on Half B)
2026-09-18  mandate v2.1: Criterion 2 is a Brier skill score against the baseline forecaster
2026-09-18  Stage 2g pre-registration: exit-geometry grid, descriptive only
2026-09-18  Stage 2g: exit-geometry grid run on the research window; prereg hash recorded
2026-09-18  Stage 2g amendment 2g-b: walk-forward confirmation, committed before it is run
2026-09-18  Stage 2g 2g-b: walk-forward confirmation run; candidate ranks 1 of 17 on 2024-01-01..2025-08-31
2026-09-20  prereg: commit 2g-w and the playbook v2.0 entry as written, before any 2g-w number
2026-09-20  Stage 2g 2g-w: weekday/weekend split of the selected cell, run as pre-registered
2026-09-20  playbook v2.0 §6: one sigma — Parkinson N=40 for band, stop, target and sizing
2026-09-20  playbook v2.0 §6: h defaults to 10, band rows exit 100% at U_h, the trail ends with v1.9
2026-09-20  playbook v2.0: fold v1.7 + v1.8 + v1.9/a/b + v2.0 into one document; CLAUDE.md points at it
2026-09-20  v2.0 §9: settle the rejected cohort from the hourly cache, with its caller
2026-09-21  playbook v2.0a: C13 engine_L permanent; A3.5 timing; live k drift recorded, 2g-k opened; 2d comparator and spot-check logged
2026-09-21  C13 in code: engine_L is the only entry reference (playbook v2.0a)
2026-09-21  docs: external review 1 (frontier model), 21 Sep 2026
2026-09-21  docs: response to external review 1 - dispositions
2026-09-21  pre-register stage 2g-k (k refit under Parkinson sigma) and stage B1 (conditional baseline)
2026-09-21  task 3 — frozen stops and the p_win grid (v2.1 §6.1, §9)
2026-09-21  task 5 — alt cap: the open BTC row's notional, else 50 bps of risk at the stop (v2.1 §4)
2026-09-21  task 7 — bar integrity: no bar feeding sigma or T for day D closes after D's mark
2026-09-22  task 4 — exit procedures (v2.1 §6.3, §10): the amend and the flip printed as actions, their cost measured
2026-09-22  task 8 — rejected-draft simulator (Mandate v2.1 Criterion 2 (c)); approved rows replayed as a check
2026-09-22  docs: external review 2 (Rules Card), 22 Sep 2026
2026-09-28  E1-a tasks 2, 3, 5: agent.executor in shadow; EXEC_HALT kill switch; exits in shadow
2026-09-28  E1-a task 4: agent.exec_diff — shadow order vs the hand order the sync adopted
2026-09-28  mandate v2.2 Execution: approval before 08:30:00 ET, placement by the executor at 08:31 ET
2026-09-28  playbook v2.1a (section 14): desk 06:10-06:30 ET (12:10-12:30 CEST); E1 pre-registration times
2026-09-28  mandate v2.2: desk window 06:10-06:30 ET from 29 Sep (playbook v2.1a); executor 06:31
2026-10-07  stage E1-a2 task 1: approvals fence green — three correction readers listed, every reader's approvals path checked
2026-10-07  stage E1-a2 task 4: exec_diff --row diffs one row's latest shadow payload (diagnostic included), shadow_action column
2026-10-07  stage E1-a2 task 5: exec.sh --dry-run validates through a recording mock; bad-hash, off-window and HALT shown with 0 validate calls
2026-10-07  stage E1-a2: dry run binds submit_validate through executor.validator(transport) so only the executor calls it (fence green)
2026-10-07  pre-register stages 2g-x (fill rule) and 2g-f (trend flip T=-1); run order for 2g-k and B1
2026-10-07  follow-up e: executor --diagnose-exit ROW_ID --date: validate=true, after the fact, the exit the shadow wrote (validate_diagnostic, not counted)
2026-10-07  v2.1b enforcement (code only; the §14 entry is MacK's commit): ticket prints "SL trigger: Last, NOT Index" (and on a take-profit TP); executor sends trigger=last on the entry+close[stop] request and on any triggered TP request
2026-10-07  playbook v2.1b: trigger reference Last; section 11 #10 window text; late-approval exclusion deferred to mandate v2.3
2026-10-07  mandate v2.3: late-approval exclusion; execution design A (entry+attached stop, hourly target check, amend-trigger exits); E1-b pre-registered
2026-10-07  E1-b item 1: entry payload is design A (Mandate v2.3) — one AddOrder: limit buy, close=stop-loss, trigger last, userref CRC32; no TP request, U_h carried as target_check (never sent)
2026-10-07  E1-b item 2: agent/target_check.py — hourly Last vs U_h for open v2.3+ rows, SHADOW ONLY (Mandate v2.3 design A)
2026-10-07  E1-b item 4 (code): Mandate v2.3 calibration eligibility — schema.calib_eligibility, approve stamps late approvals, validate_fill flags an untagged one, tear sheet scores eligible rows only with a separate late-approval bucket
2026-10-08  exec shadow 2026-10-08: executor log (Stage E1-a, written by exec.sh)
2026-10-10  stage E1 pre-registration: E1-b build note 4 — fallback dust test done (cancel_market, 519 ms unprotected); design-A 'both paths' item met
2026-10-10  stage E1-b: exit criterion amended, dust tests count
2026-10-10  pre-register stage 2g-w2 (weekend notional factor vs λ), fifth in the run order after 2g-x, 2g-f, 2g-k, B1; committed before any of the five runs
2026-10-10  playbook v2.3: executor places approved tickets; attached stop; hourly target check; amend-trigger exits; hand placement ends after EXEC_LIVE
2026-10-10  E1-b live order path, gated and dark: EXEC_LIVE = False in agent/config.py, read once (executor.exec_live)
2026-10-10  approve: playbook v2.3 rows write entry + stop legs only; the ticket prints U_h as the hourly-check level, not a leg
2026-10-10  playbook v2.3: ratification date
2026-10-10  CLAUDE.md: EXEC_LIVE exists, False; live path dark
2026-10-10  playbook v2.3 tag tied to exec_live(): playbook_tag_for(day, live) returns v2.3 only when live is True and the day is on or after the 2026-10-10 ratification; approve and drafts pass live=executor.exec_live()
2026-10-10  stage 2g-x code, committed before it runs: simulator Params flip / entry_from (defaults = Stage 2g), run-order helpers, 2g-x runner
2026-10-10  stage 2g-x results (fill rule): data/reports/stage2g_x and the spec §9 entry, committed before reading
2026-10-10  docs/notes/stage2g-x_note.md: fill rule — 2g starts at 07:00 ET, the live order at 06:31; at most 2 fills differ; replay rule A
2026-10-10  stage 2g-x note: the two rule-B mark-bar fills are BTC 2024-01-03 and AVAX 2023-12-04
2026-10-10  stage 2g-f code, committed before it runs
2026-10-10  stage 2g-f results (trend flip at T = -1): data/reports/stage2g_f and the spec §9 entry, committed before reading
2026-10-10  docs/notes/stage2g-f_note.md: T = -1 flips — time-stop share 30% -> 50%, mean R unchanged, rank 1 of 17; reading of 'the band' flagged for MacK
2026-10-10  stage 2g-k code, committed before it runs
2026-10-10  stage 2g-k code: bar index start as a Timestamp (the first run stopped on a type error before producing anything)
2026-10-10  stage 2g-k code amended before any result: refit via Stage 1's path (stage1_multi); the reproduction check removed
2026-10-10  stage 2g-k code: skip folds with no training rows for an asset, in both arms (the run stopped on an empty SOL/AVAX fold before producing anything)
2026-10-10  stage 2g-k results (k refit under Parkinson σ): data/reports/stage2g_k and the spec §9 entry, committed before reading
2026-10-10  docs/notes/stage2g-k_note.md: refit k per asset; SOL switches by the rule (0.2-point margin), others 2g-shifted; adopted k* fitted on days inside the locked holdout
2026-10-10  stage B1 code, committed before it runs
2026-10-10  stage B1 results (conditional baseline): frozen b_table.csv and the spec §9 entry, committed before reading
2026-10-10  docs/notes/stageB1_note.md: b pooled weekday 0.335 ~ driftless 0.348; ETH holds, BTC just under; weekend higher; frozen at 81fa9c7
2026-10-10  stage 2g-w2 code, committed before it runs
2026-10-10  stage 2g-w2 results (weekend notional factor vs λ): data/reports/stage2g_w2 and the spec §9 entry, committed before reading
2026-10-10  docs/notes/stage2g-w2_note.md: factor + floor refuse all weekend SOL/AVAX drafts; weekend stop exits 14.9% vs 4.5%; factor stays
2026-10-14  drafts: refuse SOL/AVAX drafts (k_pending_2gk) until config.K_REFIT_DONE; 2g-k prereg note
2026-10-14  criterion 2: mandate verdict words only; K_REFIT_DONE needs a ratified §14 k; register logs C12b
2026-10-14  ratify playbook v2.1c: T=+1 gate, SOL/AVAX refused until a k is ratified, section 10 clock
2026-10-14  preregister 2g-k2: k refit inside spec window with bootstrap SE
2026-10-14  stage 2g-k2 code (amendment 2d4078e), committed before it runs
2026-10-14  stage 2g-k2 results: data/reports/stage2g_k2/summary.json, committed before reading
2026-10-14  stage 2g-k2 note: per-asset k, SE, p5/p95, n, blocks, live k, predictions (a)/(b)
2026-10-14  stage 2g-k2 note: BTC/ETH live k 1.0446 fit includes >=354 holdout rows (Stage 6 artifacts at 7aca20d) [Certain]
2026-10-14  spec §9: Stage 2g-k2 entry; inputs register: k drift (B1 at old live k, C12b at pooled research k) after v2.1d
2026-10-14  tests: v2.1d live k — SOL at T=+1 drafts, T=0 held, live k per asset equals config.K_LIVE
2026-10-14  mandate v2.4: account carries mandate activity only; flows ledger
2026-10-14  ratify playbook v2.1d: adopt per-asset k from 2g-k2; K_REFIT_DONE
2026-10-14  preregister 2g-x2 trade-through fill rule and R0 cell-0 replay; v2.4 heading
2026-10-14  mandate v2.5: edge hypothesis; preregister E2 edge mechanism test
2026-10-14  playbook v2.1d comparator note; mandate v2.5 benchmark and falsification split; R0 B1 benchmark, R0-T0 variant, E2 power and data notes
2026-10-15  v2.1e (pending ratification): mechanical drafts behind config.MECHANICAL_DRAFTS (False); model_opinion recorded, never a gate; veto_sim model arm; HTML summary carries the no-trade reason
2026-10-15  drafts: each draft record carries its own p_win grid; mechanical drafts state an invalidation reason (pre-v2.1 days); veto_sim tags cap-bound declines
2026-10-15  ratify playbook v2.1e: mechanical drafts for every T=+1 asset passing gates; model opinion advisory and scored
2026-10-15  T15: tests run on the committed MECHANICAL_DRAFTS; pre-v2.1e tests opt into model_gated; e2e mechanical draft -> approve -> executor validate
2026-10-15  R14: repo-wide test fixture gives every test its own manifest; pytest never writes data/prices/manifest.json (and fails if it does)
2026-10-17  preregister R0-T13: trend-extended time stop, cap 20 days; R0 heading
2026-10-17  stage 2g-x2 code (trade-through fill rule), committed before it runs
2026-10-17  stage 2g-x2 code: order re-count used the ms parquet index against ns marks; use F.Bars (run stopped at the re-count check, nothing written)
2026-10-17  stage 2g-x2: per-order table written before the pre-registered hard stop (2g-x2 rate not below rule A, all four assets), committed before reading
2026-10-17  docs/notes/stage2g-x2_note.md: hard stop (2g-x2 rate equals rule A, 238 of 238; every touch traded through by >= 1.6 ticks); R0 and variants not run
2026-10-17  stage 2g-x2 code: hard stop on exceed only, as amended in 3634905; committed before the re-run
2026-10-17  stage 2g-x2 results (re-run under the amended hard stop, code 64e45ad): data/reports/stage2g_x2, committed before reading
2026-10-17  docs/notes/stage2g-x2_note.md and spec §9: 2g-x2 identical to rule A (238 of 238 fills, 0 dropped); prediction (a) fails pooled and per asset
2026-10-17  ratify playbook v2.1g: rule A is the replay fill rule (2g-x2)
2026-10-17  stage R0 code (cell 0 replay, B1, R0-T0, R0-T13), committed before it runs
2026-10-17  stage R0 code: drop agent/ imports (test_fence: rangeengine never imports agent); restate size_position, floor and live constants, pinned by agent/tests/test_stage_r0_live_parity.py
2026-10-17  stage R0 results (R0, B1, R0-T0, R0-T13; code aaa6702): data/reports/stage_r0 and the spec §9 entry, committed before reading
2026-10-17  docs/notes/stageR0_note.md: R0 Sharpe 0.27 full / 0.62 test (i); mandate replay test fails vs B1 (0.89); T13 no live change, cell 0 stands; T0 confirms the trend gate
2026-10-17  time_stop_date: seven-day count for every date except the live v1.x weekday desk (2026-09-12..19); scripts/run_stage.sh stops on any test failure
2026-10-17  ratify playbook v2.1h: R0 results, cell 0 as control arm; mandate v2.6: research leg falsified, decomposition caveat; preregister R0-U2, 5a, E5, TF1, KQ, B2
2026-10-17  stage R0-V code (U2, 5a, E5, TF1, KQ, B2), committed before it runs
2026-10-17  stage R0-V U2 results (code 85495ce): data/reports/stage_r0v/U2 and spec §9, committed before reading
2026-10-17  stage R0-V 5a results (code 85495ce): data/reports/stage_r0v/5a and spec §9, committed before reading
2026-10-17  stage R0-V E5 results (code 85495ce): data/reports/stage_r0v/E5 and spec §9, committed before reading
2026-10-17  stage R0-V TF1 results (code 85495ce): data/reports/stage_r0v/TF1 and spec §9, committed before reading
2026-10-17  stage R0-V 5a results, re-run after d1ca72b (the four files of 1710d3e reproduced byte for byte): summary and spec §9, committed before reading
2026-10-17  stage R0-V KQ results (code 85495ce, boot guard d1ca72b): data/reports/stage_r0v/KQ and spec §9, committed before reading
2026-10-17  stage R0-V B2 results (code 85495ce, boot guard d1ca72b): data/reports/stage_r0v/B2 and spec §9, committed before reading
2026-10-17  docs/notes/stageR0V_*_note.md: six R0 variants judged; KQ the only decision-rule pass (+0.215 ± 0.125 vs R0 fixed-k, post-warm-up), candidate for a §14 entry; B2 inside −15%
2026-10-17  scripts/run_stages.sh: run stages in order through run_stage.sh, never piped; stop at the first failure and name the stages not run
2026-10-17  docs/multiple_comparison_ledger.md: new; family F1 (R0, T0, T13, six R0-V variants): 6 decision tests, 1 pass (KQ), P(>=1 pass | no effect) ~65%; earlier stages not yet entered
2026-10-17  ratify playbook v2.1i: quarterly k refit schedule, first refit at holdout spend; B2 reported beside B1
2026-10-17  audit T10: time stop on or after its day; with no sheet the flip reads the last committed sheet; tickets expire at the end of the 06:30-06:45 ET send window; send-time gate on the live entry
2026-10-17  audit T11: remove the cancel+market fallback; a refused amend (or a network error with the stop unfired) writes EXEC_HALT and sends nothing else
2026-10-17  audit T12: a partial uncommitted sheet no longer blocks every exit; the executor reads the last committed sheet (HEAD version, else the latest earlier committed day) and logs it in mark_source and note
2026-10-17  audit T7: approve --set accepts only the six §9 fields; any other field (entry, σ, k, λ, weekend flag, asset, size) is refused before anything is written
2026-10-17  audit T8: every job logs its installed plist local time against the Mac's current UTC offset; a mismatch is a line in morning_failures.log
2026-10-17  audit R18: exec.sh commits only the executor's own files (exec_shadow.csv, exec_shadow_diff.csv, orders.csv) and only this run's changes; a file dirty before the run is a failure line, never committed
2026-10-17  audit R27: the prompt SHA test asserts the literal v2.1e SHA-256 (bb6130e0…), not the file against itself
2026-10-27  audit T8: ET gate — each daily launchd job installed at two local candidates one hour apart; et_gate runs the body only on the scheduled ET minute
2026-12-07  Stage 5 pre-registration: range-sized basket, ten tokens, risk level 20; replication and one holdout scoring; committed with the exploratory record before any Stage 5 code is written
2026-12-07  Stage 5: amendments A1-A7, basket rule, research panel, fetcher, runner and tests; committed before anything runs
2026-12-07  Stage 5: amendment A8, names taken in sorted order so the output repeats bit for bit; run log and disclosure; committed before the first run
2026-12-07  Stage 5 R1a, R1b, R2: outputs committed before they are read
2026-12-08  Stage 5: amendment A9, holdout marks after 23 May 2026 from the Coin Metrics community API, join checks J1 and J2; the coverage probe; run log; committed before any holdout code
2026-12-08  Stage 5: holdout code under A9: API fetcher, holdout panel, join check J1, runner H with its gate, tests; committed before any of it runs
2026-12-08  Stage 5 J1: outputs committed before they are read
2026-12-08  Stage 5 H: the holdout, scored once; outputs committed before they are read
2026-12-08  Stage 5: holdout result recorded: run log, disclosures, erratum to section 7; spec section 9 entries; ledger family F2
2026-12-08  Mandate v5: the range-sized basket of Stage 5: paper, then risk level 10, then 20; CLAUDE.md points to it
2026-12-08  Stage 5: amendment A10, the live data path for mandate v5 (marks, volumes, join checks J3 and J4); its probe; run log and disclosure; committed before any live code
2026-12-08  Stage 5 live data path (A10): the daily fetch with join check J4, the live door, join check J3, their tests; the probe in the run log; committed before any of it runs
2026-12-08  Stage 5 live data path: join checks J4 and J3, results
2026-12-08  Stage 5: amendment A11, the daily sheet and the paper book of mandate v5; run log of J4 and J3; disclosure
2026-12-08  Mandate v5 sheet (A11): the paper book, the daily sheet with the Monday list, the hourly job; their tests; CLAUDE.md
```
