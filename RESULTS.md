# Results scorecard

## Test details

- Date range tested: November 11, 2026 to December 10, 2026 (21 US trading sessions)
- Sample size: 3 Breakout calls (2 completed, 1 pending)
- Data source: Yahoo Finance via yfinance
- Strategy version: YOLO Breakout Quality Rater, frozen December 9, 2026

## Results

- Win rate: 50.00% (1 win out of 2 completed calls), at both transaction cost assumptions.
- Average strategy return: -0.33% at 0.10% cost and -0.43% at 0.20% cost.
- Base rate: 37.74% at 0.10% cost and 36.61% at 0.20% cost, based on 1,232 completed eligible stock-days.
- Buy-and-hold baseline: -6.63% for the equal-weighted portfolio of 77 stocks, from November 10 to December 10, 2026, after 0.10% transaction cost.

## Notes

- The sample size is below 30 because only three Breakout calls were generated during the 21-session testing window. Only two had completed outcomes; one remained pending.
- Pending outcomes were excluded from win-rate and average-return calculations.
- The base rate includes all eligible stock-days, not just Breakout calls. It is therefore different from the strategy win rate.
- The optimized rating calculation matched the original walk-forward method for three stocks across 63 stock-day records. A full 77-stock comparison was not completed because of runtime limitations.
- The future-data invariance test passed, supporting the consistency of historical ratings when future data is added.
- The dataset uses a current S&P 500 Financials constituent snapshot, which may introduce survivorship bias.
- The small number of completed Breakout calls means the results are not sufficient to establish the strategy's long-term effectiveness.
