# YOLO: You Only Long Once

![YOLO: You Only Long Once, FIN1209 Group 1](docs/yolo-banner.jpg)

### A FIN1209 project for rating and testing stock breakouts

**Live Streamlit app:** [Open YOLO Stock Ratings](https://renluvkei-g1-yolo-srcapp-bc2nwi.streamlit.app/)

[![CI](https://github.com/renluvkei/G1-YOLO/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/renluvkei/G1-YOLO/actions/workflows/ci.yml)

YOLO checks whether a stock has broken above recent resistance with support from its longer trend and trading volume. It rates 77 S&P 500 Financials stocks, shows the latest saved ratings in two interfaces, and compares the frozen rules against historical market data.

> **For education only. This project is not financial advice and does not recommend buying or selling any security.**

## What the project does

1. Downloads daily stock prices from Yahoo Finance using `yfinance` and reports missing or incomplete data.
2. Applies the team’s frozen price-and-volume rules to assign **Breakout**, **Watch**, or **No signal** ratings.
3. Shows ratings, rule checks, and explanations in a Streamlit app and a chart dashboard.
4. Runs a walk-forward backtest and compares breakout calls with a base rate and an equal-weight buy-and-hold baseline.

The program uses price and volume only. It does not use company earnings, revenue, or other fundamentals.

## The rating rules

A **Breakout** is a scored buy call and requires all three rules on the same session:

- **Resistance break:** the first close above the highest adjusted close of the previous 20 trading sessions.
- **Trend confirmation:** the adjusted close is above a rising 50-session simple moving average.
- **Volume confirmation:** volume is at least 1.5 times its average over the prior 20 sessions.

**Watch** and **No signal** are not scored calls. The program also applies a cooldown so one ticker cannot create overlapping scored calls during an open five-session trade. See [STRATEGY.md](STRATEGY.md) for the complete frozen rules and [docs/backtesting.md](docs/backtesting.md) for the evaluation method.

## Official test snapshot

The official test covers **November 11–December 10, 2026**, using 77 tickers and 21 US trading sessions.

| Measure | Result |
| --- | ---: |
| Breakout calls | 3 total: 2 completed, 1 pending |
| Win rate | 50% (1 win from only 2 completed calls, after the assumed 0.10% cost) |
| Equal-weight buy-and-hold baseline | -6.63% (November 10–December 10, 2026; 77 stocks; 0.10% transaction cost) |

This is a very small number of completed calls, so it cannot establish how the strategy may perform over time. The full scorecard, base rate, assumptions, and limitations are in [RESULTS.md](RESULTS.md).

## Install and run the app

### 1. Get the project

Install Python 3.11 (the version used by the project CI) and Git. In PowerShell, clone the repository and move into its folder:

```powershell
git clone https://github.com/renluvkei/G1-YOLO.git
cd G1-YOLO
```

You can also use **Code → Download ZIP** on GitHub and open PowerShell in the extracted `G1-YOLO` folder.

### 2. Install dependencies and launch the app

The repository includes a saved price snapshot, so you can open the Streamlit app without downloading fresh data first. Run these commands from the project root:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run src/app.py
```

`src/app.py` is the Streamlit entry point. It reads `data/universe.csv` and `data/prices.csv` using paths relative to the checked-out project, so the app does not depend on files elsewhere on the computer. The saved price snapshot is included in Git; refreshing it is optional.

### Run in a clean environment

The following Windows PowerShell commands create an isolated environment and install the app and data-pipeline dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run src/app.py
```

On macOS or Linux, use:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run src/app.py
```

## Deploy on Streamlit Community Cloud

The repository root contains `.streamlit/config.toml`; deploy with **Main file path** set to `src/app.py`. The app uses the committed CSV snapshot and does not currently require API keys or Streamlit secrets. Keep any future `.streamlit/secrets.toml` file out of Git; it is ignored by `.gitignore` and can be added to the app's **Settings → Secrets** in Community Cloud when a feature actually requires a secret.

The application is already present on the repository's `main` branch. For future code changes, push a feature branch and open a pull request targeting `main`.

### Deploy from another computer

Install Git and Python 3.11 on the other computer, then clone the main branch and launch the app locally to confirm setup:

```powershell
git clone --branch main https://github.com/renluvkei/G1-YOLO.git
cd G1-YOLO
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run src/app.py
```

For macOS or Linux, replace the environment setup and launch commands with:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run src/app.py
```

Then sign in to [share.streamlit.io](https://share.streamlit.io/) with an account that can access the GitHub repository, select **Create app**, choose `renluvkei/G1-YOLO`, branch `main`, and file path `src/app.py`, then deploy. No local GitHub account configuration from the original computer is needed; the second computer and Streamlit account need their own GitHub access.

When the app is running locally, Streamlit prints a local address (usually `http://localhost:8501`). Open it on the same computer while the terminal is still running. This address is only for local use; to open the hosted app, use the **Live Streamlit app** link near the top of this README. Keep the terminal window open while using a local app; press `Ctrl+C` there to stop it.

### Open the chart dashboard

The static dashboard shows the adjusted-close chart, resistance, 50-session average, volume comparison, rating, and rule details. From the repository root:

```powershell
py -m src.build_dashboard_data
py -m http.server 8000
```

Open <http://localhost:8000/dashboard.html> in your browser.

## Refresh data or run the backtest

To download fresh data for the tracked universe:

```powershell
py src/download_prices.py
```

The downloader writes `data/prices.csv` and data-quality reports. Re-downloading can change the prices and results; the official scorecard was calculated from the saved snapshot documented in `RESULTS.md` and `data/SHA256SUMS.txt`.

To rerun the official 21-session backtest using the saved price file:

```powershell
py -m src.run_backtest
```

The runner reads the local CSV; it does not download prices. See [docs/data-pipeline.md](docs/data-pipeline.md) for downloader options and generated reports.

## Run the tests

```powershell
py -m pip install -r requirements-dev.txt
py -m pytest tests/ -q
```

## Repository guide

| Path | What it contains |
| --- | --- |
| `src/` | Price downloader, frozen signal rules, backtest tools, and Streamlit app |
| `data/` | 77-stock universe, saved price snapshot, and backtest artifacts |
| `tests/` | Regression tests for ratings, data handling, dashboards, and backtesting |
| `dashboard.html` | Static chart and rule-details dashboard |
| `STRATEGY.md` | Team-approved frozen strategy card |
| `RESULTS.md` | Official test results, comparison, and limitations |
| `docs/` | Data, workflow, fair-play, rubric, and submission guidance |

## Project background

Built by **FIN1209 Group 1**. The project follows the course’s technical-analysis material and the starter pack’s fair-play rules: freeze the strategy before testing, avoid look-ahead leakage, report the sample size and baseline, and disclose limitations.
