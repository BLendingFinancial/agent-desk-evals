# CLAUDE.md — standing rules for ~/trading

Read this in full at the start of every session. These rules override any task instruction that conflicts with them.

## Project

Governing documents, in order:
1. **Mandate** — `docs/mandate_v5.md` (8 Dec 2026). Read it first. The range-sized basket of Stage 5: on paper, then live at risk level 10, then at 20; USD cash base on Kraken; scored on rule adherence, the range, risk, then P&L (reported with SE). `docs/mandate_v2.md` governs the record before v5 and the parts v5 keeps. The earlier junior-PM mandate (ratios as objectives) is superseded.
2. **Playbook** — `docs/playbook_v2.0.md` (20 Sep 2026). Retired for new positions by mandate v5 §6; it governs the rows opened under it. The rules the v2 desk traded on: sizing, stops, targets, exits, book limits, the routine, the firewall. It folds v1.7 + the v1.8/v1.9 change sets + the v2.0 entry into one document; `docs/playbook_v2.0_fold_notes.md` lists what the fold could not place. The change-set files (`playbook_v1.7_changes.md`, `playbook_v1.8_changes.md`, `playbook_v1.9_changes.md`) and `playbook_v1.7.md` stay as the record of each decision and of the v1.0–v1.7 change log — they no longer govern.
3. **Pre-registrations** — `docs/stage2*_preregistration.md` and `docs/stage5_preregistration.md` (mandate v5's rule is its §3). A mechanical change cites one; amendments are committed before any number in them is computed.

A row is governed by the rules it was opened with: rows carrying `playbook=v2.0` in notes follow v2.0, and `2026-09-16-d1` (opened under v1.9) keeps the §6.1 daily-L trail and the C15 desk check.

Current workstreams: the Range Engine (`docs/range_engine_spec.md`, risk layer only — all strategy families closed), the Desk Agent (`agent/`, Phases 1–2 built), the vendor archive QA (gated on the compact-layout fix).

## Repo layout

```
~/trading/
  CLAUDE.md
  docs/                 # specs, write-ups
  extract/              # [vendor] OCR extractor — DO NOT MODIFY, DO NOT IMPORT FROM
  data/                 # STORAGE, not code
    pdfs/               # vendor PDFs (gitignored) — DO NOT READ
    out/                # vendor-derived CSV — DO NOT READ
    prices/             # parquet cache + manifest.json (gitignored)
  journal/              # live trade journal (imports rangeengine.metrics)
  rangeengine/          # the engine — public data only
    data/               # fetch CODE (fetch_crypto.py etc.), not storage
    engine/             # vol.py, trend.py, bands.py
    calibrate/          # coverage.py, walkforward.py
    strategy/           # rules.py, sizing.py
    backtest/           # engine.py
    metrics.py          # SHARED by backtest and journal — the only metrics implementation
    reports/
```

`rangeengine/data/` is code; `data/prices/` is where parquet files go. Do not confuse them.

## Hard rules

1. **No [vendor] content in the range engine.** Nothing under `rangeengine/` may read from `data/pdfs/`, `data/out/`, or `extract/`, or import from `extract/`. Public market data only (CCXT, yfinance, Deribit DVOL). The 112 vendor rows may be compared against later, in a notebook, in memory, as a sanity check — never as a fitting target, never persisted alongside engine output.
2. **No P&L tuning before Stage 1.** Parameters are chosen by coverage calibration (containment vs target, sharpness, conditional coverage by vol quintile and trend state). Do not write, run, or report a backtest P&L until Stage 1 is complete and reviewed by MacK.
3. **Annualization tests on every vol estimator.** Crypto √365, equities √252. Each estimator in `rangeengine/engine/vol.py` gets a test against a hand-computed sample and an assertion that the annualization factor matches the asset class.
4. **Execution after band computation, never at the mark.** Any backtest fill uses the first tradeable price after the 06:00 America/New_York decision timestamp.
5. **Stop and report at each build step.** Follow spec §7 in order. Complete one step, report what was built and what the numbers say, then wait. Hard stop after step 4 (BTC only, symmetric bands, coverage table) — do not start step 5 without explicit go-ahead.
6. **One metrics implementation.** `rangeengine/metrics.py`. Nothing else computes Sharpe, Sortino, Calmar, PF, max DD, or R-multiples.
7. **Tests never write to `journal/`.** Any test that needs a journal path uses a temporary directory. This is enforced by the autouse fixture in `rangeengine/tests/conftest.py`: it redirects the daily journal to a temp directory for every test and fails the test if anything under `journal/` is created, modified or deleted.

## Execution (Mandate v2 Amendment v2.2, 28 Sep 2026; Stage E1, `docs/stageE1_preregistration.md`)

- **No code path places, amends or cancels an order except `agent/executor.py`**, and there only inside a function
  whose first statement asserts `EXEC_LIVE is True`. `EXEC_LIVE` is False, lives only in `agent/executor.py`, has no
  command-line switch, and is absent from `agent/config.py` until stage E1-b. `agent/tests/test_exec_fence.py` scans
  every call site.
- **Stage E1-a is shadow only.** No exec key exists. The executor reads the venue through the read-only client and
  writes the orders it would send, with every gate result, to `journal/exec_shadow.csv`; the operator places by hand.
- **`journal/approvals.csv` is written only by `agent/approve.py`.** The executor acts only on an approval whose
  ticket hash its legs reproduce.
- **`journal/EXEC_HALT` stops all execution.** The executor exits before reading anything; the brief prints HALT.

## Vendor content

- **Vendor content is never committed.** `data/out/` and `data/vendor/` are gitignored. Anything derived from vendor material stays local.
- **Do not push this repo** until the vendor-derived files removed in `f26520d` (`data/out/risk_ranges.csv`, `data/out/pages.json`) are purged from git history. They remain in commits before `f26520d`; a plain remove does not erase them from history.
- The publisher granted written permission (2026-09-14) to use AI systems to reverse-engineer the [vendor] model/process for personal and corporate trading performance; a competing research product is out of scope and not planned; scripted archive download confirmed in writing 2026-09-14. See `docs/permissions/[vendor]_2026-09-14.md`. Vendor work lives in `vendor/` and `extract/`, outside `rangeengine/`; rule 1 stands as a product-safety fence.

## Data rules

- Cache to parquet under `data/prices/{asset}_{granularity}.parquet`; never re-fetch inside a loop.
- Store UTC; convert to `America/New_York` only at the decision boundary.
- Log every fetch's row count and date range to `data/prices/manifest.json`.
- Report every hourly gap > 2h. Any such gap is a hard stop until MacK signs off in data/prices/manifest.json under gap_signoff; signed-off gaps are accepted as-is, no fill, no interpolation.

## Environment

- Use `.venv/bin/python` and `.venv/bin/pytest` explicitly — the venv is not activated in your shell.
- Install packages with `.venv/bin/pip install <pkg>` and record them in `requirements.txt`.
- One-off tool, deliberately NOT in `requirements.txt`: `git-filter-repo`, installed into `.venv` on 28 Sep 2026 for the vendor-history purge (MacK's instruction). It is not a dependency of any code.
- `data/pdfs/` and `~/[vendor]-pdfs-backup/` are never to be deleted or modified.
- Gitignored: `.venv/`, `__pycache__/`, `*.pyc`, `data/pdfs/`, `data/prices/`, `.claude/settings.local.json`.

## Reporting

- Your own tests passing is not validation. State which outputs need an independent spot-check by MacK before they count as correct.
- Tag claims by confidence: [Certain] / [Likely] / [Guessing].
- When something fails, report the failure and the root cause. Do not silently work around it.
- **A caveat written as a code comment is not reported.** If a comment or docstring says "even though",
  "still", or "mismatch" — anything of the form "X is done this way although Y is true" — then Y is a line
  in the report and, where it concerns a rule or a live parameter, a line in the results log too. The comment
  stays; it is not a substitute. Adopted 21 Sep 2026 after the live-k drift (`rangeengine/daily.py` applying
  the IVOL-fitted k* = 1.0446 to a Parkinson σ) reached only `export_daily_bands.py`'s docstring, a commit
  message and the chat reply, and had to be found by MacK's own spot-check instead of being read off the
  Stage 2d report. A commit message is not a report either.
- Do not cite earlier CTA figures (Sharpe 2.74, PF 16.34) — unverified, unrelated to this work.


## Execution (updated 7 Oct 2026)
Stage E1-a2 is live in shadow: agent/executor.py signs real AddOrder requests with the exec key and sends them with validate=true only. EXEC_LIVE does not exist in config; no code path can place. See docs/stageE1_preregistration.md amendment E1-a2.


## Execution (updated 10 Oct 2026)
agent/config.py defines EXEC_LIVE = False. The live order path exists in agent/executor.py behind that flag and is dark; only validate=true calls reach the venue. EXEC_LIVE becomes True only by a one-line commit from MacK with its own section 14 entry, after the E1-b criterion in docs/stageE1_preregistration.md is met. See playbook v2.3 (fafa10c) and docs/notes/stageE1_report.md.

## Basket sheet (mandate v5, 8 Dec 2026; `docs/stage5_preregistration.md` A10 and A11)
- `scripts/basket.sh` (launchd `com.lynepass.trading.basket`, minute 45 of every hour) builds the daily sheet of mandate v5 §6 under `journal/basket/sheets/`: one JSON and one Markdown file for each mark date, committed by path. `.venv/bin/python -m rangeengine.basket_sheet status` gives the run of sheets and the Monday decisions; `show` prints the last sheet.
- A sheet is written once and never replaced, by hand or by code. The paper book's state is in the last sheet's JSON.
- `rangeengine/basket_book.py` is the scored loop of `rangeengine/strategy/stage5.py` taken one mark at a time, and a test holds the two to the same equity to the last bit. Neither changes without an amendment to the Stage 5 pre-registration.
- The sheet reads marks through `rangeengine/data/cm_live.py` only. Nothing under `rangeengine/calibrate`, `backtest`, `reports` or `strategy` imports `cm_live`, `basket_live`, `basket_sheet` or `basket_book`.
- The sheet places nothing. Mandate v5 §6: no code places, amends or cancels an order.
