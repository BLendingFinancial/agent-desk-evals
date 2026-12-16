# agent-desk-evals

How one operator runs, constrains and scores AI agents on a live crypto trading desk.

This is a curated export from a private repository (752 commits, 11 Sep to 15 Dec 2026).
**AI coding agents (Claude Code) wrote the code**, under the rules in `rules/`. My part is the
direction, the ratification of every rule and the independent spot-checks. The full repository
stays private because it holds account records and a research vendor's licensed material.
I'm glad to walk through it live.

Brandon K. MacKinnon · Toronto · brandon@brandonmackinnon.com ·
[LinkedIn](https://www.linkedin.com/in/brandon-k-mackinnon)

## The system in four lines

1. Each morning a Claude model reads a frozen snapshot and proposes up to two trade theses,
   each with a probability.
2. Code computes every stop, size and price. The model may not set them.
3. A human approves each ticket. An order executor exists behind a hard-off flag and has only
   ever run in shadow.
4. Everything above is scored: the model's forecasts, the drafts the human rejected, the
   human's own rule-keeping, and the experiments themselves.

Seven live positions were traded this way between 16 Sep and 17 Oct 2026. The desk was then
retired in favour of a written basket rule.

## Where to look

| If you care about | Open | What it shows |
| --- | --- | --- |
| Rules that persist across agent sessions | `rules/CLAUDE.md` | The standing rules the coding agent reads at the start of every session, including one adopted after a failure (see Reporting). |
| Access controls on an agent | `rules/settings.json` | The permission list. The agent cannot read fenced data, edit its own rules file, push, or hard-reset. |
| What the model may and may not say | `prompt/drafts.md` | The proposer prompt. The model proposes a thesis and a probability and nothing else. |
| Prompt changes that cannot slip in | `tests/test_prompt_sha.py` | One prompt file. Its SHA-256 is printed in every brief and pinned by this test. |
| Scoring an agent's forecasts | `evals/calibration.py` | Brier skill score against a code-computed baseline, a date-block bootstrap, and a pass rule fixed in advance. |
| Scoring what the human vetoed | `evals/veto_sim.py`, `evals/rejected.py` | A replay of the drafts the desk did not take, with the cohorts defined before any number was read. |
| A baseline that is not a language model | `tests/test_mechanical_drafts.py` | A mechanical arm drafts every eligible asset. The model's opinion is recorded, never applied, and scored as a third arm. |
| Keeping an agent away from order entry | `tests/test_exec_fence.py` | A static scan of every call site. Order endpoints may appear in one module, behind one flag. |
| Keeping licensed data out of the engine | `tests/test_fence_vendor.py` | A static import fence, checked by reading the source and not by running it. |
| Honest standard errors | `evals/bootstrap.py`, `evals/metrics.py` | A circular block bootstrap, and the single metrics implementation shared by backtest and journal. |
| Counting the experiments | `records/multiple_comparison_ledger.md` | Judged tests with their bars and outcomes, pass or fail, and the false-pass arithmetic. |
| Outside review | `records/review1_response.md` | A second frontier model's findings and what was done with each. |
| The order things happened in | `HISTORY.md` | Selected commit subjects, unedited. Look for "committed before reading". |

## What the record says, including what did not work

- **No trading rule has passed as a source of return.** Strategy families and later variants
  were pre-registered and judged. Of six variants judged in October 2026, one passed, against
  a 65% chance of at least one false pass. The ledger says which stages it does not yet count.
- **The model's forecasting skill is unjudged.** The calibration test needs 60 closed trades
  and the record has seven. The replay cohorts are small as well: 10 rows for drafts the desk
  did not take, and 6 approved rows replayed as a check on the simulator.
- **Predictions are scored.** The expected result is committed before each experiment and
  judged afterwards. 33 judged, 24 held.
- **The human is scored too.** The breach log holds 18 breaches of the written rules in six
  weeks, mine. That is one reason order placement was being moved to code, in shadow, before
  the desk was retired.
- **A failure became a rule.** A live band parameter fitted for one volatility estimator was
  being applied to another. The agent had noted it only in a docstring and a commit message.
  I found it by spot-check. The rule that followed is in `rules/CLAUDE.md` under Reporting:
  anything a comment hedges is a line in the report.
- **An outside model reviewed the design.** Fourteen findings became nine rule changes, two
  pre-registered stages, five code tasks and two reasoned rejections.
- **An audit ended in tests.** A four-pass, read-only agent audit of the decision path
  (15 Oct 2026) produced numbered findings. The fixes landed as commits and tests named for
  the finding; see `HISTORY.md` on 17 Oct.

## Size

- About 26,000 lines of Python in 128 source files, with 1,111 test functions in 105 test
  files. 690 of those test functions cover the agent package.
- Nine pre-registrations and 53 frozen morning snapshots.
- 752 commits in three months.

## What this export is not

- **Not runnable.** The files import private modules. They are here to be read.
- **Not hand-written.** Agents wrote the code. I can explain every rule and every experiment.
  I do not claim the keystrokes.
- **Not an edge.** Nothing here claims a return.

## Redactions

- The research vendor's name is replaced by `[vendor]` in `rules/`, and one internal agent
  name by `Desk Agent`. Nothing else in the copied files was changed.
- No account balances, order records or trade rows are included.

## Next

A pre-registered replay of the 53 frozen snapshots across several models, scoring schema
violations, overrides, calibration and cost per draft.
