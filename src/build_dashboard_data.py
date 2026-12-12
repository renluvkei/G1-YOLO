"""Build the dashboard's read-only JSON from frozen price data and signal logic."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from src.signals import rate_signals


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PRICES = ROOT / "data" / "prices.csv"
DEFAULT_OUTPUT = ROOT / "data" / "dashboard_data.json"
CHART_COLUMNS = [
    "Date",
    "Adj_Close",
    "Volume",
    "resistance_20",
    "sma_50",
    "sma_50_lag_10",
    "avg_volume_20",
    "volume_ratio",
    "eligible",
    "rule1_resistance_break",
    "rule2_trend_up",
    "rule3_volume_confirms",
    "rating",
    "scored_call",
    "reasons",
]


def build_dashboard_data(
    prices_path: Path = DEFAULT_PRICES,
    output_path: Path = DEFAULT_OUTPUT,
) -> dict:
    """Rate frozen prices with the project's strategy code and write chart JSON."""
    prices_path = Path(prices_path)
    output_path = Path(output_path)
    if not prices_path.is_file():
        raise FileNotFoundError(
            f"{prices_path} is missing. Use the frozen data/prices.csv snapshot."
        )

    prices = pd.read_csv(prices_path)
    required = {"Date", "Ticker", "Adj_Close", "Volume"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"prices.csv is missing columns: {sorted(missing)}")
    prices["Date"] = pd.to_datetime(prices["Date"], errors="coerce").dt.normalize()
    prices["Ticker"] = prices["Ticker"].astype("string").str.strip().str.upper()
    prices = prices.dropna(subset=["Date", "Ticker"])
    if prices.empty:
        raise ValueError("prices.csv has no usable price rows.")

    ratings = rate_signals(prices)
    if ratings.empty:
        raise ValueError("The frozen price data produced no dashboard ratings.")
    missing_ratings = set(CHART_COLUMNS + ["Ticker"]) - set(ratings.columns)
    if missing_ratings:
        raise ValueError(
            f"Strategy ratings are missing dashboard columns: {sorted(missing_ratings)}"
        )
    ratings["Date"] = pd.to_datetime(ratings["Date"], errors="coerce").dt.normalize()
    ratings = ratings.dropna(subset=["Date", "Ticker"])

    series = {}
    for ticker, group in ratings.groupby("Ticker", sort=True):
        records = group.sort_values("Date", kind="stable").tail(60)[CHART_COLUMNS].copy()
        records["Date"] = records["Date"].dt.strftime("%Y-%m-%d")
        if len(records) > 1:
            records.loc[records.index[:-1], "reasons"] = None
        records = records.astype(object).where(pd.notna(records), None)
        series[str(ticker)] = records.to_dict(orient="records")

    snapshot_hash = hashlib.sha256(prices_path.read_bytes()).hexdigest()
    cutoff = ratings["Date"].max()
    payload = {
        "source": "Frozen Yahoo Finance snapshot via yfinance",
        "cutoff_date": cutoff.strftime("%Y-%m-%d"),
        "price_snapshot_sha256": snapshot_hash,
        "tickers": sorted(series),
        "series": series,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, allow_nan=False), encoding="utf-8")
    return payload


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prices", type=Path, default=DEFAULT_PRICES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    payload = build_dashboard_data(args.prices, args.output)
    print(
        f"Dashboard data: {args.output} ({len(payload['tickers'])} tickers; "
        f"cutoff {payload['cutoff_date']}; SHA-256 {payload['price_snapshot_sha256']})"
    )


if __name__ == "__main__":
    main()
