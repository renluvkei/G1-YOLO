# Results scorecard

## Test details and provenance

- Test window: November 11, 2026 through December 10, 2026 (21 US trading sessions).
- Universe: 77 tickers; 170,719 saved price rows.
- Final price-data cutoff: December 10, 2026.
- Strategy: YOLO Breakout Quality Rater, frozen in commit [`09658378cd2169ed51dd208505a248865e1ab37c`](https://github.com/renluvkei/G1-YOLO/commit/09658378cd2169ed51dd208505a248865e1ab37c) (`docs: freeze approved strategy card`, December 9, 2026).
- Data source and capture: Yahoo Finance through yfinance; captured at `2026-12-10T17:53:23.442644+00:00`. The request covered January 1, 2018 through December 11, 2026 inclusive. All 77 requested tickers had saved data; none failed.
- Price convention: `Open`, `High`, `Low`, and `Close` are raw Yahoo prices. `Adj_Open` is derived from `Adj_Close / Close`; `Adj_Close` is Yahoo adjusted close.
- Frozen price snapshot SHA-256: `61f4371f5cf8d2992065417b496f4be4807611229c2c9ff802e582f0a0742c90` (`data/prices.csv`). Verify the bundled dataset files from the repository root with `sha256sum -c data/SHA256SUMS.txt`.
- The exact snapshot and its capture metadata, universe, quality report, and missing-ticker report are included under `data/`. Re-downloading from Yahoo may produce different values and is not an exact reproduction.
- Strategy-window comparison: all 1,617 production rating rows were compared against the prefix-by-prefix reference over all 77 tickers. There were zero mismatched rows and zero mismatched cells.
- Test reporting: the PR summary's 24-test count was incorrect; the CI run reported 26. After adding the fixture-command smoke check and strengthening the optimized-path future-data invariance test, the current full local suite passes 29 tests.

## Breakout results

There were **3 scored Breakout calls**: **2 completed and 1 pending**. Pending outcomes are excluded from performance metrics.

| Round-trip cost | Completed calls | Wins | Win rate | Average net return |
| --- | ---: | ---: | ---: | ---: |
| 0.10% | 2 | 1 | 50.00% | -0.33% |
| 0.20% | 2 | 1 | 50.00% | -0.43% |

## Eligible stock-day base rate

There were **1,617 eligible stock-days** in the official test window: **1,232 completed outcomes** and **385 pending outcomes**. Pending outcomes are excluded from the base-rate denominator.

| Round-trip cost | Completed eligible outcomes | Positive net return | Average net return |
| --- | ---: | ---: | ---: |
| 0.10% | 1,232 | 37.74% | -1.35% |
| 0.20% | 1,232 | 36.61% | -1.45% |

## Baseline and limitations

- Equal-weight buy-and-hold return: **-6.63%** for 77 stocks, November 10 through December 10, 2026, after 0.10% transaction cost.
- Only two scored calls had complete outcomes, so this short window is not enough to establish long-term strategy performance.
- The universe is a current S&P 500 Financials constituent snapshot applied to historical data and may introduce survivorship bias.
