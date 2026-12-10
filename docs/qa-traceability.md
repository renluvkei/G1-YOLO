# QA traceability

**Checked:** 2026-12-10

**Purpose:** Connect the frozen strategy and submission requirements to their code, tests, and reported evidence. This is a review aid; it does not change `STRATEGY.md` or approve work that is still in a pull request.

Update this page when implementation PRs are reviewed and merged. Keep pending items marked pending until there is evidence in the repository.

## Strategy rules

| Frozen requirement | Implementation and test evidence | QA status |
|---|---|---|
| Rule 1: first close above the highest adjusted close of the prior 20 sessions | Proposed implementation in [`src/signals.py`](../src/signals.py), tests in [`tests/test_signals.py`](../tests/test_signals.py). | **In review:** [PR #20](https://github.com/renluvkei/G1-YOLO/pull/20). Adjusted-close handling needs the requested fix before approval; raw `Close` must not be assumed adjusted. |
| Rule 2: adjusted close above a rising 50-session SMA | Proposed implementation in `src/signals.py`; numeric strategy example in `tests/test_signals.py`. | **In review:** PR #20. Confirm against the final merged code. |
| Rule 3: signal-day volume at least 1.5 times the average of the prior 20 sessions | Proposed implementation in `src/signals.py`; tests cover the numeric example, weak volume, and zero average volume. | **In review:** PR #20. Confirm against the final merged code. |
| Breakout, Watch, and No signal labels, including the 2%-below-resistance Watch condition | Proposed implementation in `src/signals.py`; tests cover weak-volume Watch and the 2% boundary. | **In review:** PR #20. Confirm that reasons and displayed values remain consistent with `STRATEGY.md`. |
| One scored call per ticker through the five-session exit; repeated valid signals are labeled but not scored | Proposed implementation and cooldown boundary test in `src/signals.py` and `tests/test_signals.py`. | **In review:** PR #20. Confirm the open window covers the signal session through t+5 and permits a new call at t+6. |
| Ratings show passed/failed rules and relevant values; insufficient or invalid data cannot create a scored call | Proposed implementation and eligibility/reason tests in `src/signals.py` and `tests/test_signals.py`. | **In review:** PR #20. Confirm the final code requires the adjusted-price input specified by the frozen strategy. |

## Backtest, data, and interface

| Requirement | Evidence to check | QA status |
|---|---|---|
| Use the frozen 77-stock universe and document its source and capture date | [`data/universe.csv`](../data/universe.csv) and [`data/UNIVERSE_SOURCES.md`](../data/UNIVERSE_SOURCES.md), added in [PR #5](https://github.com/renluvkei/G1-YOLO/pull/5). | **Merged.** When reviewing results, check that the backtest uses this saved list and discloses survivorship bias. |
| Use trading sessions, the official 21-session signal window, next-session adjusted-open entry, fifth-session adjusted-close exit, pending outcomes, and no look-ahead | [`STRATEGY.md`](../STRATEGY.md), [`docs/backtesting.md`](backtesting.md), and the eventual backtest implementation. | **Pending:** [Issue #14](https://github.com/renluvkei/G1-YOLO/issues/14). Check the implementation and its tests when submitted. |
| Report exact dates, eligible stock-days, scored and pending calls, win rate and average net return at both costs, base rate, and buy-and-hold comparison | [`RESULTS.md`](../RESULTS.md) and the eventual backtest output. | **Pending:** Issue #14; `RESULTS.md` is still a template. Do not fill it with estimates. |
| Show the ratings, rule reasons, relevant data, and educational disclaimer in a usable interface | The eventual app and its user-facing disclaimer. The repository README already contains the project disclaimer. | **Pending:** [Issue #15](https://github.com/renluvkei/G1-YOLO/issues/15). Check the actual app after the frontend PR is submitted. |

## Review routine

For each implementation PR, compare its behavior with [`STRATEGY.md`](../STRATEGY.md), check the relevant tests and CI, verify that the description matches the diff, and look for secrets or look-ahead leakage. If behavior changes, check that its documentation changes too. Before submission, use [`docs/submission-checklist.md`](submission-checklist.md) and both repository and video rubrics.
