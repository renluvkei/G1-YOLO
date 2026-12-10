
#!/usr/bin/env python3
"""Download daily OHLCV history for the S&P 500 Financials universe."""

from __future__ import annotations

import argparse
import json
import logging
import re
import time
from datetime import date
from pathlib import Path

import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
UNIVERSE = DATA / "universe.csv"


def args_parser():
    parser = argparse.ArgumentParser(
        description="Download daily stock data using yfinance."
    )
    parser.add_argument(
        "--start",
        default="2018-01-01",
        help="First date, YYYY-MM-DD (default 2018-01-01)."
    )
    parser.add_argument(
        "--end",
        default=None,
        help="Last date inclusive; defaults to today."
    )
    parser.add_argument(
        "--pause",
        type=float,
        default=0.20,
        help="Pause between ticker requests in seconds."
    )
    return parser.parse_args()


def read_universe():
    if not UNIVERSE.exists():
        raise FileNotFoundError(
            f"Cannot find {UNIVERSE}. Place universe.csv in data/."
        )

    universe = pd.read_csv(UNIVERSE)

    required = {"ticker", "company_name", "sector", "sub_industry"}
    missing = required - set(universe.columns)

    if missing:
        raise ValueError(
            f"universe.csv is missing required columns: {sorted(missing)}"
        )

    universe = universe.dropna(subset=["ticker"]).copy()
    universe["ticker"] = (
        universe["ticker"].astype(str).str.strip().str.upper()
    )
    universe = universe[universe["ticker"] != ""]

    if universe["ticker"].duplicated().any():
        duplicates = universe.loc[
            universe["ticker"].duplicated(), "ticker"
        ].tolist()
        raise ValueError(f"Duplicate ticker(s): {duplicates}")

    if not universe["sector"].astype(str).str.strip().eq("Financials").all():
        raise ValueError(
            "All rows in this universe are expected to have sector=Financials."
        )

    return universe


def yahoo_symbol(symbol: str) -> str:
    # Yahoo Finance uses BRK-B for the source symbol BRK.B.
    return re.sub(r"\.", "-", symbol)


def fetch_one(source_ticker: str, start: str, end_exclusive: str):
    provider_ticker = yahoo_symbol(source_ticker)

    hist = yf.Ticker(provider_ticker).history(
        start=start,
        end=end_exclusive,
        interval="1d",
        auto_adjust=False,
        actions=False,
        repair=True,
        raise_errors=True
    )

    if hist is None or hist.empty:
        return pd.DataFrame(), provider_ticker

    hist = hist.copy()

    idx = pd.to_datetime(hist.index)

    if getattr(idx, "tz", None) is not None:
        idx = idx.tz_localize(None)

    hist.index = idx
    hist.index.name = "Date"

    required_price_columns = [
        "Open", "High", "Low", "Close", "Adj Close", "Volume"
    ]

    for column in required_price_columns:
        if column not in hist.columns:
            hist[column] = pd.NA

    out = hist[required_price_columns].reset_index()

    out["Ticker"] = source_ticker
    out["Provider_Ticker"] = provider_ticker

    out = out.rename(columns={"Adj Close": "Adj_Close"})

    numeric_columns = [
        "Open", "High", "Low", "Close", "Adj_Close", "Volume"
    ]

    for column in numeric_columns:
        out[column] = pd.to_numeric(out[column], errors="coerce")

    # Derive adjusted opening price using the closing-price adjustment factor.
    # This applies the same adjustment convention to Open and Close.
    adjustment_factor = out["Adj_Close"].div(
        out["Close"].where(out["Close"] != 0)
    )

    out["Adj_Open"] = out["Open"] * adjustment_factor

    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")

    return out, provider_ticker


def main():
    args = args_parser()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s: %(message)s"
    )

    start = pd.Timestamp(args.start)

    end_inclusive = (
        pd.Timestamp(args.end)
        if args.end
        else pd.Timestamp(date.today())
    )

    if start > end_inclusive:
        raise ValueError("--start must be on or before --end")

    end_exclusive = (
        end_inclusive + pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d")

    universe = read_universe()

    logging.info("Universe loaded: %d tickers", len(universe))

    all_data = []
    missing = []
    quality = []

    for _, row in universe.iterrows():

        ticker = row["ticker"]
        company = row["company_name"]

        try:
            df, provider_symbol = fetch_one(
                ticker,
                start.strftime("%Y-%m-%d"),
                end_exclusive
            )

            if df.empty:

                missing.append({
                    "ticker": ticker,
                    "company_name": company,
                    "reason": "No data returned"
                })

                quality.append({
                    "ticker": ticker,
                    "company_name": company,
                    "rows_saved": 0,
                    "first_date": "",
                    "last_date": "",
                    "rows_missing_close_or_volume": 0,
                    "rows_missing_adjusted_prices": 0,
                    "status": "NO_DATA",
                    "provider_ticker": provider_symbol
                })

                logging.warning("%s: no data returned", ticker)

            else:

                # Remove rows without the essential raw Close or Volume.
                bad_core = df["Close"].isna() | df["Volume"].isna()

                dropped = int(bad_core.sum())

                df = df.loc[~bad_core].copy()

                # Count rows without usable adjusted prices.
                bad_adjusted = (
                    df["Adj_Open"].isna()
                    | df["Adj_Close"].isna()
                )

                missing_adjusted = int(bad_adjusted.sum())

                if df.empty:

                    missing.append({
                        "ticker": ticker,
                        "company_name": company,
                        "reason": "Rows returned but Close/Volume were missing"
                    })

                    status = "NO_VALID_CLOSE_VOLUME"

                else:

                    all_data.append(df)

                    if dropped > 0 and missing_adjusted > 0:
                        status = "PARTIAL_ROWS_DROPPED_AND_MISSING_ADJUSTED"
                    elif dropped > 0:
                        status = "PARTIAL_ROWS_DROPPED"
                    elif missing_adjusted > 0:
                        status = "MISSING_ADJUSTED_VALUES"
                    else:
                        status = "OK"

                quality.append({
                    "ticker": ticker,
                    "company_name": company,
                    "rows_saved": len(df),
                    "first_date": (
                        df["Date"].min() if len(df) else ""
                    ),
                    "last_date": (
                        df["Date"].max() if len(df) else ""
                    ),
                    "rows_missing_close_or_volume": dropped,
                    "rows_missing_adjusted_prices": missing_adjusted,
                    "status": status,
                    "provider_ticker": provider_symbol
                })

                logging.info(
                    "%s: %d rows (%s)",
                    ticker,
                    len(df),
                    status
                )

        except Exception as exc:

            missing.append({
                "ticker": ticker,
                "company_name": company,
                "reason": f"{type(exc).__name__}: {exc}"
            })

            quality.append({
                "ticker": ticker,
                "company_name": company,
                "rows_saved": 0,
                "first_date": "",
                "last_date": "",
                "rows_missing_close_or_volume": 0,
                "rows_missing_adjusted_prices": 0,
                "status": "ERROR",
                "provider_ticker": yahoo_symbol(ticker)
            })

            logging.exception(
                "%s: download failed; continuing to next ticker",
                ticker
            )

        time.sleep(max(0.0, args.pause))

    DATA.mkdir(exist_ok=True)

    columns = [
        "Date",
        "Ticker",
        "Provider_Ticker",
        "Open",
        "High",
        "Low",
        "Close",
        "Adj_Open",
        "Adj_Close",
        "Volume"
    ]

    prices = (
        pd.concat(all_data, ignore_index=True)
        if all_data
        else pd.DataFrame(columns=columns)
    )

    if not prices.empty:
        prices = prices[columns].sort_values(["Ticker", "Date"])

    prices.to_csv(DATA / "prices.csv", index=False)

    pd.DataFrame(
        missing,
        columns=["ticker", "company_name", "reason"]
    ).to_csv(DATA / "missing_tickers.csv", index=False)

    quality_columns = [
        "ticker",
        "company_name",
        "rows_saved",
        "first_date",
        "last_date",
        "rows_missing_close_or_volume",
        "rows_missing_adjusted_prices",
        "status",
        "provider_ticker"
    ]

    pd.DataFrame(
        quality,
        columns=quality_columns
    ).to_csv(DATA / "data_quality_report.csv", index=False)

    meta = {
        "data_source": "Yahoo Finance via yfinance",
        "captured_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "requested_start": start.strftime("%Y-%m-%d"),
        "requested_end_inclusive": end_inclusive.strftime("%Y-%m-%d"),
        "universe_file": "data/universe.csv",
        "tickers_requested": int(len(universe)),
        "tickers_with_saved_data": (
            int(prices["Ticker"].nunique())
            if not prices.empty else 0
        ),
        "tickers_missing_or_failed": int(len(missing)),
        "price_rows_saved": int(len(prices)),
        "price_file": "data/prices.csv",
        "missing_file": "data/missing_tickers.csv",
        "quality_file": "data/data_quality_report.csv",
        "price_convention": (
            "Open, High, Low and Close are raw Yahoo Finance prices. "
            "Adj_Open is derived using the Adj_Close/Close adjustment factor. "
            "Adj_Close is Yahoo Finance adjusted close. "
            "The frozen strategy must use Adj_Open for trade entry "
            "and Adj_Close for closing-price rules."
        ),
        "adjusted_price_validation": (
            "data_quality_report.csv reports rows missing Adj_Open "
            "or Adj_Close in rows_missing_adjusted_prices. "
            "Such rows must not be used for adjusted-price strategy calculations."
        ),
        "backtest_note": (
            "Only rate a date using data available on or before that date. "
            "A five-trading-day outcome requires five later valid sessions "
            "for that ticker; otherwise count it as pending."
        ),
        "universe_note": (
            "Current constituent snapshot can introduce survivorship bias "
            "in historical backtests."
        )
    }

    (DATA / "download_metadata.json").write_text(
        json.dumps(meta, indent=2),
        encoding="utf-8"
    )

    logging.info(
        "DONE: %d tickers requested; %d tickers with data; "
        "%d missing/failed; %d rows saved.",
        len(universe),
        meta["tickers_with_saved_data"],
        len(missing),
        len(prices)
    )

    print(
        "\nCreated: data/prices.csv, data/missing_tickers.csv, "
        "data/data_quality_report.csv, data/download_metadata.json"
    )


if __name__ == "__main__":
    main()
