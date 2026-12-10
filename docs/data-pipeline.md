# Stock Data Pipeline Documentation

This component downloads daily historical stock market data for the 77 financial tickers in the project's universe using Yahoo Finance through the Python `yfinance` library.

## 1. Requirements

- Python 3
- Windows Python launcher (`py`)
- Internet connection

## 2. Project Files

- `universe.csv` — Contains the 77-ticker stock universe.
- `UNIVERSE_SOURCES.md` — Documents the source and limitations of the ticker universe.
- `../src/download_prices.py` — Python script used to download daily stock prices.
- `../requirements.txt` — Required Python packages.
- `../run_pipeline.bat` — Windows batch runner.

## 3. Installation

Open the project root folder in Command Prompt.

Install the required dependencies:

```powershell
py -m pip install -r requirements.txt
```

## 4. Running the Downloader

Run the downloader using the default date range:

```powershell
py src/download_prices.py
```

The default start date is January 1, 2018. The end date defaults to the current date.

To specify a custom date range:

```powershell
py src/download_prices.py --start 2018-01-01 --end 2026-12-10
```

The end date is inclusive.

To add a pause between ticker requests:

```powershell
py src/download_prices.py --start 2018-01-01 --end 2026-12-10 --pause 1
```

## 5. Generated Output Files

The downloader creates or updates the following files inside this directory:

| File | Description |
|---|---|
| `prices.csv` | Daily stock price records for successfully downloaded tickers. |
| `missing_tickers.csv` | Tickers with unavailable data or request errors. |
| `data_quality_report.csv` | Per-ticker row counts, date ranges, dropped rows, and status. |
| `download_metadata.json` | Data source, capture time, date range, and summary counts. |

These files are generated when the downloader runs. They are not automatically included simply because the source code is present in the repository.

## 6. Price Data Columns

The generated `prices.csv` contains:

- `Date`
- `Ticker`
- `Provider_Ticker`
- `Open`
- `High`
- `Low`
- `Close`
- `Adj_Open`
- `Adj_Close`
- `Volume`

`Ticker` preserves the original universe symbol. `Provider_Ticker` records any Yahoo Finance symbol conversion, such as `BRK.B` to `BRK-B`.

## 7. Adjusted Price Convention

`Adj_Close` is Yahoo Finance's adjusted closing price.

`Adj_Open` is derived using the daily adjustment factor:

`Adj_Open = Open × (Adj_Close / Close)`

The frozen strategy must use:

- `Adj_Open` for trade entry.
- `Adj_Close` for closing-price rules.

Rows with missing adjusted values are identified in the `rows_missing_adjusted_prices` field of `data_quality_report.csv`. These rows should be excluded from adjusted-price calculations.

## 8. Backtesting Considerations

- Do not use future rows to calculate historical ratings.
- Maintain consistent adjusted-price conventions between signals, trade entries, and forward returns.
- A five-trading-day outcome requires five later valid trading sessions for the same ticker.
- If the required future sessions are unavailable, classify the outcome as pending.
- Using current S&P 500 constituents in historical testing may introduce survivorship bias.
- Inspect missing-ticker and data-quality reports. Disclose unavailable or incomplete records instead of silently dropping symbols.

## 9. Latest Local Validation Snapshot

Last validated: December 10, 2026.

| Metric | Result |
|---|---:|
| Requested tickers | 77 |
| Tickers with data | 77 |
| Missing or failed tickers | 0 |
| Total records | 170,642 |
| Rows missing adjusted prices | 0 |
| Data start date | 2018-01-02 |
| Data end date | 2026-12-09 |

These figures describe the validated local execution and may change when the downloader is run again.