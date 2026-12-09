# G1-YOLO — Jaleisha's Daily Stock Data Downloader

This project component downloads daily OHLCV data for the 77 Financials tickers in Kellie's
submitted universe snapshot using Yahoo Finance through `yfinance`.

## Included files
- `data/universe.csv` — ticker universe copied from the files shown in GitHub PR #5.
- `data/UNIVERSE_SOURCES.md` — provenance and limitations recorded in that PR.
- `src/download_prices.py` — downloader; continues when an individual ticker fails.
- `requirements.txt` — Python dependencies.
- `run_pipeline.bat` — Windows double-click runner.

## Run on Windows
1. Install Python 3 and make sure the Python launcher `py` is available.
2. Open this folder in VS Code, or double-click `run_pipeline.bat`.
3. In VS Code Terminal, run:
   ```powershell
   py -m pip install -r requirements.txt
   py src/download_prices.py
   ```
4. Default range: 2018-01-01 through the current date. Optional custom range:
   ```powershell
   py src/download_prices.py --start 2015-01-01 --end 2026-12-10
   ```
   End date is inclusive.

## Outputs (created after running)
- `data/prices.csv`: one row per ticker and trading date; includes Open, High, Low, Close,
  Adj_Close and Volume. Original source ticker is retained; Provider_Ticker records any
  Yahoo Finance symbol conversion (BRK.B -> BRK-B).
- `data/missing_tickers.csv`: tickers with no usable data or request errors.
- `data/data_quality_report.csv`: per-ticker row counts, date range, dropped rows and status.
- `data/download_metadata.json`: source, capture time, date range and summary counts.

## Backtesting cautions
- Do not use future rows to calculate a historical rating.
- Use either Close or Adj_Close consistently; do not mix conventions between signals and
  forward returns.
- A five-trading-day outcome needs five later valid trading sessions for the same ticker.
  If they are not available yet, count the call as pending rather than a completed outcome.
- Current S&P 500 constituents used in historical testing can cause survivorship bias.
- Yahoo Finance availability and ticker mappings can change; inspect the missing and quality
  reports and disclose failures instead of silently dropping symbols.

## Important status
The CSV is the 77-row snapshot shown in Kellie's open PR #5. The PR has not yet been merged
into `main` in the GitHub view checked for this package. Confirm the PR branch/file against the
latest repository before submitting or opening your own PR.
