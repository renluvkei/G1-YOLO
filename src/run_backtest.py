"""Run the official YOLO strategy backtest and base-rate analysis."""

import json
from pathlib import Path

import pandas as pd

from src.signals import rate_signals
from src.backtest_shaira import (
    fast_walk_forward_ratings,
    simulate_breakout_trades,
    calculate_scorecard,
    buy_and_hold_baseline,
)
from src.backtest_base_rate import (
    simulate_base_rate,
    calculate_base_rate,
)


def main():
    # Load the downloaded price data.
    prices = pd.read_csv("data/prices.csv")
    prices["Date"] = pd.to_datetime(prices["Date"])

    # Identify the latest 21 US trading sessions.
    trading_dates = sorted(prices["Date"].dropna().unique())
    window_dates = trading_dates[-21:]

    start_date = pd.Timestamp(window_dates[0])
    end_date = pd.Timestamp(window_dates[-1])

    print(f"Official test window: {start_date.date()} to {end_date.date()}")

    # Generate ratings using only information available on each date.
    ratings = fast_walk_forward_ratings(
        prices,
        rate_signals,
        start_date=start_date,
        end_date=end_date,
    )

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
