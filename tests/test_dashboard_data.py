import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_builder_uses_frozen_signal_logic_and_records_snapshot(tmp_path):
    dates = pd.bdate_range("2026-01-05", periods=85)
    prices = pd.DataFrame({
        "Date": dates,
        "Ticker": ["AAA"] * len(dates),
        "Adj_Open": [100.0] * len(dates),
        "Adj_Close": [100.0] * len(dates),
        "Volume": [1000.0] * len(dates),
    })
    prices_path = tmp_path / "prices.csv"
    output_path = tmp_path / "dashboard_data.json"
    prices.to_csv(prices_path, index=False)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.build_dashboard_data",
            "--prices",
            str(prices_path),
            "--output",
            str(output_path),
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["tickers"] == ["AAA"]
    assert payload["cutoff_date"] == dates[-1].strftime("%Y-%m-%d")
    assert payload["price_snapshot_sha256"] == hashlib.sha256(
        prices_path.read_bytes()
    ).hexdigest()

    records = payload["series"]["AAA"]
    assert len(records) == 60
    latest = records[-1]
    assert latest["eligible"] is True
    assert latest["rating"] == "No signal"
    assert latest["rule1_resistance_break"] is False
    assert latest["rule2_trend_up"] is False
    assert latest["rule3_volume_confirms"] is False
    assert "SMA50" in latest["reasons"]
