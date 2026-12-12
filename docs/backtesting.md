# Backtesting

A backtest is how you measure accuracy or win rate before you trust your program. These rules keep the test honest.

## The rules

1. No look-ahead leakage. At the moment of each simulated prediction, use only data that would have actually been available before that date. Do not let information from after the prediction date (including today's restated fundamentals) leak into the inputs.
2. Trading days only. Skip weekends and US market holidays. Do not count or interpolate non-trading days.
3. A train/test split or a walk-forward split. Do not build your rule's parameters on the same data you test it on. A walk-forward split (test on a window, then slide forward and repeat) is the stronger choice and is what `toolbox/backtest.py` uses.
4. A naive baseline. Always compare your result against simply buying and holding over the same period. A strategy that cannot beat buy-and-hold is still worth reporting, honestly.
5. Report metrics plainly: win rate and/or accuracy, sample size (number of calls made), the exact date range tested, and the baseline result for comparison.

## "Past month" and sample size

- "Past month" means the last 21 US trading days before your team's final run. Print the exact start and end dates in your results.
- One stock for one month is around 21 calls, too few to mean much alone. Aim for at least 30 calls across your test (more stocks, more calls per stock, or a longer window). If you end up with fewer than 30, say so in your results and explain why.

## Where this is scored

Backtest rigor is worth 20 of the 100 repository rubric points (see `rubric-repo.md`). The grading rewards careful, honest measurement, not a flashy number. One month of profit is mostly luck. A careful test with a modest result scores better than a flashy result with a leaky test.

## Reporting

Fill in `RESULTS.md` (copied to the root of your team's repository during setup) with your scorecard. `toolbox/backtest.py`, if you use it, prints this scorecard directly from a run.

## This repository's runner and frozen snapshot

From the repository root, run the backtest with:

```sh
python -m src.run_backtest
```

`src.run_backtest` reads the local `data/prices.csv`; it never downloads data. Pass `--prices PATH` to run against another snapshot. It writes daily ratings to `data/backtest_ratings.csv` by default; pass `--ratings-output PATH` to choose another location. The test suite smoke-checks the actual module command against generated fixture data, so that check does not depend on the production snapshot.

The frozen dataset consists of `data/prices.csv`, `data/universe.csv`, `data/download_metadata.json`, `data/data_quality_report.csv`, and `data/missing_tickers.csv`; checksums are in `data/SHA256SUMS.txt`. The price snapshot and reports must be included with a checkout to reproduce the scorecard. Re-downloading may produce different historical values and is not an exact reproduction. Verify the files from the repository root with:

```sh
sha256sum -c data/SHA256SUMS.txt
```

The ratings CSV has one row per ticker and window date. It includes the price fields and `resistance_20`, `sma_50`, `sma_50_lag_10`, `avg_volume_20`, `volume_ratio`, `pct_below_resistance`, `eligible`, `rule1_resistance_break`, `rule2_trend_up`, `rule3_volume_confirms`, `in_cooldown`, `scored_call`, `rating`, and `reasons`. A dashboard can consume `Date`, `Ticker`, `rating`, `scored_call`, and the rule/indicator fields; dates serialize as ISO `YYYY-MM-DD` values.

## Frozen run and expected results

The verified run uses the 21 US trading sessions from November 11 through December 10, 2026. The dataset's actual last date is December 10, 2026. Expected scorecard values are:

- Eligible stock-days: 1,617 total; 1,232 completed and 385 pending.
- Breakout calls: 3 total; 2 completed and 1 pending.
- Win rate: 50.00% (1 win among 2 completed calls).
- Average strategy return: -0.33% at 0.10% cost and -0.43% at 0.20% cost.
- Base rate: 37.74% at 0.10% cost and 36.61% at 0.20% cost, calculated over completed eligible stock-days.
- Buy-and-hold baseline: -6.63% for the equal-weighted 77-stock portfolio.

The universe is a current constituent snapshot applied to historical prices and may introduce survivorship bias; see `data/UNIVERSE_SOURCES.md`.

The runner rates each ticker once using data through the official window end, then selects window dates. Its signal callback computes each output row causally from that row and earlier rows: rolling indicators look backward, and cooldown state is processed in chronological order. Future rows beyond the window end are excluded. The generic `fast_walk_forward_ratings` helper invokes its callback separately for every signal date and passes only that ticker's history through the date. The callback must still calculate each row causally; centered windows, reverse-time operations, and global future-dependent state are invalid. A future-data invariance test protects this behavior.

## Using the toolbox backtest script

`toolbox/backtest.py` is optional. It:
- Takes a prediction function you write (or the placeholder in `toolbox/strategy_example.py`).
- Runs a walk-forward split over your chosen date range.
- Computes the buy-and-hold baseline over the same range.
- Prints the shared scorecard fields: win rate/accuracy, sample size, date range, and baseline comparison.

You can write your own backtest instead. If you do, report the same scorecard fields so your results are comparable to other teams'.
