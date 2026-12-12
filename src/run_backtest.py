"""Run the official YOLO strategy backtest and base-rate analysis."""

import argparse
import json
from pathlib import Path
import pandas as pd

from src.signals import rate_signals, rate_signals_window
from src.backtest_shaira import (
    causal_signal_window_ratings,
    simulate_breakout_trades,
    calculate_scorecard,
    buy_and_hold_baseline,
)
from src.backtest_base_rate import (
    simulate_base_rate,
    calculate_base_rate,
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prices", default="data/prices.csv",
        help="input price snapshot CSV (default: data/prices.csv)",
    )
    parser.add_argument(
        "--ratings-output", default="data/backtest_ratings.csv",
        help="write daily window ratings to this CSV (default: data/backtest_ratings.csv)",
    )
    args = parser.parse_args(argv)

    # Load the frozen price snapshot; the runner never downloads data.
    prices = pd.read_csv(args.prices)
    prices["Date"] = pd.to_datetime(prices["Date"])

    # Identify the latest 21 US trading sessions.
    trading_dates = sorted(prices["Date"].dropna().unique())
    window_dates = trading_dates[-21:]

    start_date = pd.Timestamp(window_dates[0])
    end_date = pd.Timestamp(window_dates[-1])

    print(f"Official test window: {start_date.date()} to {end_date.date()}")

    # Generate ratings using only information available on each date.
    ratings = causal_signal_window_ratings(
        prices,
        rate_signals,
        start_date=start_date,
        end_date=end_date,
        progress_fn=lambda done, total: print(
            f"Rated {done}/{total} tickers", flush=True
        ),
        window_rate_signals_fn=rate_signals_window,
    )
    ratings_path = Path(args.ratings_output)
    ratings_path.parent.mkdir(parents=True, exist_ok=True)
    ratings.to_csv(ratings_path, index=False)
    print(f"Ratings CSV: {ratings_path}")

    # Calculate actual Breakout trade outcomes.
    trades = simulate_breakout_trades(prices, ratings)
    scorecard = calculate_scorecard(trades)

    # Calculate the base rate using every eligible stock-day.
    eligible_days = ratings.loc[
        ratings["eligible"].fillna(False).astype(bool),
        ["Date", "Ticker", "eligible"],
    ].copy()

    base_outcomes = simulate_base_rate(prices, eligible_days)
    base_rate = calculate_base_rate(base_outcomes)

    # Calculate the equal-weighted buy-and-hold benchmark.
    baseline = buy_and_hold_baseline(
        prices,
        start_date,
        end_date,
    )

    # Print the results.
    print("\nRATING SUMMARY")
    print(ratings["rating"].value_counts(dropna=False))

    print("\nSTRATEGY SCORECARD")
    print(json.dumps(scorecard, indent=4, default=str))

    print("\nBASE-RATE SUMMARY")
    print(json.dumps(base_rate, indent=4, default=str))

    print("\nBUY-AND-HOLD BASELINE")
    print(baseline)


if __name__ == "__main__":
    main()
