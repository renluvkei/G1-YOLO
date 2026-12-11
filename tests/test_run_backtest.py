import subprocess
import sys

import pandas as pd


def test_module_entry_point_smoke_with_fixture_data(tmp_path):
    fixture = tmp_path / "fixture_prices.csv"
    ratings_output = tmp_path / "ratings.csv"
    dates = pd.bdate_range("2026-01-01", periods=70)
    pd.DataFrame({
        "Date": dates,
        "Ticker": ["AAA"] * len(dates),
        "Provider_Ticker": ["AAA"] * len(dates),
        "Open": [100.0] * len(dates),
        "High": [102.0] * len(dates),
        "Low": [99.0] * len(dates),
        "Close": [101.0] * len(dates),
        "Adj_Open": [100.0] * len(dates),
        "Adj_Close": [101.0] * len(dates),
        "Volume": [1000] * len(dates),
    }).to_csv(fixture, index=False)

    completed = subprocess.run(
        [
            sys.executable, "-m", "src.run_backtest",
            "--prices", str(fixture),
            "--ratings-output", str(ratings_output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert "Official test window:" in completed.stdout
    assert "RATING SUMMARY" in completed.stdout
    assert "STRATEGY SCORECARD" in completed.stdout
    assert ratings_output.exists()
    ratings = pd.read_csv(ratings_output)
    assert len(ratings) == 21
    assert {"Date", "Ticker", "rating", "scored_call", "eligible"}.issubset(
        ratings.columns
    )
    assert ratings["Ticker"].eq("AAA").all()
