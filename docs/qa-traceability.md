# QA traceability

**Checked:** 2026-12-12

This page connects the frozen strategy and repository submission requirements to the merged implementation, tests, and reported evidence. It is a review aid; it does not replace the official video review.

## Strategy and ratings

| Requirement | Implementation and evidence | Status |
|---|---|---|
| First adjusted close above the highest adjusted close in the previous 20 sessions | `src/signals.py`; first-crossing and prior-window cases in `tests/test_signals.py`; [PR #20](https://github.com/renluvkei/G1-YOLO/pull/20). | **Merged and tested.** The signal day is excluded from resistance. |
| Adjusted close above a rising 50-session SMA | `src/signals.py` and `tests/test_signals.py`; frozen rule in `STRATEGY.md`; [PR #20](https://github.com/renluvkei/G1-YOLO/pull/20). | **Merged and tested.** The SMA is compared with its value 10 sessions earlier. |
| Signal-day volume at least 1.5 times the prior 20-session average | `src/signals.py` and `tests/test_signals.py`; frozen rule in `STRATEGY.md`; [PR #20](https://github.com/renluvkei/G1-YOLO/pull/20). | **Merged and tested.** Signal-day volume is excluded from its average. |
| Breakout, Watch, and No signal ratings, the 2%-below-resistance Watch condition, and a five-session cooldown | `src/signals.py`; boundary, rating, cooldown, and reason tests in `tests/test_signals.py`; [PR #20](https://github.com/renluvkei/G1-YOLO/pull/20). | **Merged and tested.** Only Breakout calls are scored. |
| Invalid or insufficient inputs cannot produce a scored call; rating reasons explain rule outcomes | `src/signals.py` and `tests/test_signals.py`; Streamlit and chart-dashboard displays; [PRs #20](https://github.com/renluvkei/G1-YOLO/pull/20), [#35](https://github.com/renluvkei/G1-YOLO/pull/35), and [#44](https://github.com/renluvkei/G1-YOLO/pull/44). | **Merged and tested.** |

## Data, backtest, and results

| Requirement | Implementation and evidence | Status |
|---|---|---|
| Free US-stock data and a frozen, documented 77-stock universe | Yahoo Finance through `yfinance`; `data/universe.csv`, `data/UNIVERSE_SOURCES.md`, saved price snapshot and checksums; [PRs #5](https://github.com/renluvkei/G1-YOLO/pull/5) and [#34](https://github.com/renluvkei/G1-YOLO/pull/34). | **Complete.** Current-constituent survivorship bias is disclosed. |
| Honest test using trading sessions, past-only inputs, and frozen rules | `src/run_backtest.py`, `src/backtest_shaira.py`, and the future-data invariance tests; strategy frozen before the official run in `STRATEGY.md`; [PRs #4](https://github.com/renluvkei/G1-YOLO/pull/4), [#23](https://github.com/renluvkei/G1-YOLO/pull/23), and [#34](https://github.com/renluvkei/G1-YOLO/pull/34). | **Merged and tested.** The official signal window is 21 US sessions, November 11–December 10, 2026. |
| Next-session adjusted-open entry, fifth-session adjusted-close exit, costs, and pending outcomes | `STRATEGY.md`, `src/run_backtest.py`, `src/backtest_base_rate.py`, and `tests/test_run_backtest.py`; [PR #34](https://github.com/renluvkei/G1-YOLO/pull/34). | **Merged and tested.** Incomplete outcomes are marked pending and excluded from performance metrics. |
| Scorecard includes dates, sample size, win rate, average return, base rate, and buy-and-hold comparison | `RESULTS.md` and `data/backtest_ratings.csv`; [PR #34](https://github.com/renluvkei/G1-YOLO/pull/34). | **Complete.** There were 3 Breakout calls, 2 completed and 1 pending; the two-call sample limitation is stated. |

The 77-stock equal-weight baseline is reported as **November 10–December 10, 2026**, while the signal window is **November 11–December 10, 2026**. The baseline starts one session earlier; those dates are now made explicit in the README and scorecard.

## Application and repository checks

| Requirement | Evidence | Status |
|---|---|---|
| Usable interface showing stock selection, ratings, charts, rule checks, and reasons | `src/app.py` and `dashboard.html`; [PR #35](https://github.com/renluvkei/G1-YOLO/pull/35), [#36](https://github.com/renluvkei/G1-YOLO/pull/36), [#42](https://github.com/renluvkei/G1-YOLO/pull/42), [#43](https://github.com/renluvkei/G1-YOLO/pull/43), and [#44](https://github.com/renluvkei/G1-YOLO/pull/44). | **Complete.** The Streamlit app and dashboard use saved data. |
| Educational disclaimer visible in README and app | `README.md` and `src/app.py`; [PR #36](https://github.com/renluvkei/G1-YOLO/pull/36). | **Complete.** |
| Project test suite passes | `py -m pytest tests/ -q` run against `main` on 2026-12-12. | **30 passed.** Latest UI PR #44 also reports passing CI. |
| Contribution record agrees with merged work | `ROLES.md` and merged pull request history. | **Updated through PR #44.** |
| Branch protection requires review and blocks direct pushes | `TEAM.md` records that it was enabled; branch-protection details could not be read by the connected GitHub account. | **Requires confirmation by a repository owner/admin in GitHub Settings.** |
| No `.env` file committed | Tracked-file listing for the current `main` tree. | **No tracked `.env` file found.** |

Video requirements are not assessed on this page; the video remains tracked separately in Issue #16. Before submission, confirm branch protection as noted above and review the finished video against `docs/rubric-video.md` and `docs/video-guide.md`.
