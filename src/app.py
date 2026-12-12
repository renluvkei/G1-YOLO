"""Streamlit interface for viewing the latest YOLO stock rating."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from signals import rate_ticker


ROOT = Path(__file__).resolve().parents[1]
UNIVERSE_PATH = ROOT / "data" / "universe.csv"
PRICES_PATH = ROOT / "data" / "prices.csv"


@st.cache_data(show_spinner=False)
def load_universe() -> pd.DataFrame:
    """Load the frozen list of tracked stocks."""
    if not UNIVERSE_PATH.exists():
        raise FileNotFoundError(f"Cannot find the stock list at {UNIVERSE_PATH}.")

    universe = pd.read_csv(UNIVERSE_PATH)
    required = {"ticker", "company_name"}
    missing = required - set(universe.columns)
    if missing:
        raise ValueError(f"The stock list is missing columns: {sorted(missing)}")

    universe = universe.dropna(subset=["ticker"]).copy()
    universe["ticker"] = universe["ticker"].astype(str).str.strip().str.upper()
    universe["company_name"] = universe["company_name"].fillna("").astype(str)
    universe = universe[universe["ticker"] != ""].drop_duplicates("ticker")
    return universe.sort_values("ticker").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_prices(file_path: Path, file_version: tuple[int, int]) -> pd.DataFrame:
    """Load saved daily prices created by the project data pipeline."""
    # file_version is part of Streamlit's cache key; it changes when the CSV is rewritten.
    if not file_path.exists():
        raise FileNotFoundError

    prices = pd.read_csv(file_path)
    required = {"Ticker", "Date", "Adj_Close", "Volume"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"The saved price file is missing columns: {sorted(missing)}")

    prices["Ticker"] = prices["Ticker"].astype(str).str.strip().str.upper()
    return prices


def show_rating(rating: str) -> None:
    """Show the returned rating without changing its meaning."""
    if rating == "Breakout":
        st.success(f"Rating: {rating}")
    elif rating == "Watch" or rating.startswith("Breakout (repeat"):
        st.warning(f"Rating: {rating}")
    else:
        st.info(f"Rating: {rating}")


def main() -> None:
    st.set_page_config(page_title="YOLO Stock Ratings", layout="centered")

    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(ellipse at 12% 0%, rgba(41, 98, 255, 0.12), transparent 36%),
                var(--background-color);
        }
        [data-testid="stMainBlockContainer"] {
            padding-top: 2.75rem;
            padding-bottom: 3rem;
        }
        h1 {
            letter-spacing: -0.035em;
            font-weight: 750;
        }
        h2 {
            letter-spacing: -0.02em;
        }
        [data-testid="stSelectbox"] label,
        [data-testid="stMetricLabel"] {
            font-weight: 600;
        }
        [data-testid="stSelectbox"] [role="combobox"] {
            border-radius: 0.75rem;
        }
        [data-testid="stAlert"] {
            border: 1px solid rgba(128, 128, 128, 0.2);
            border-radius: 0.85rem;
        }
        [data-testid="stMetric"] {
            padding: 1rem 1.15rem;
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 0.85rem;
            background: rgba(128, 128, 128, 0.06);
        }
        [data-testid="stMetricValue"] {
            font-weight: 700;
            letter-spacing: -0.025em;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.caption("FIN1209 · MARKET SIGNALS")
    st.title("YOLO Breakout Quality Rater")
    st.info("Educational project only. This is not financial advice.")
    st.caption("Choose a tracked Financials stock to view its latest saved rating.")

    try:
        universe = load_universe()
    except (OSError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not load the tracked stock list: {exc}")
        return

    if universe.empty:
        st.warning("The tracked stock list is empty.")
        return

    companies = universe.set_index("ticker")["company_name"].to_dict()
    ticker = st.selectbox(
        "Select a stock",
        options=universe["ticker"].tolist(),
        format_func=lambda symbol: (
            f"{symbol} - {companies[symbol]}" if companies[symbol] else symbol
        ),
    )

    try:
        price_file = PRICES_PATH.stat()
        file_version = (price_file.st_mtime_ns, price_file.st_size)
        prices = load_prices(PRICES_PATH, file_version)
    except FileNotFoundError:
        st.warning(
            "No saved price history was found. From the project folder, run "
            "`python src/download_prices.py`, then reopen or refresh this page."
        )
        return
    except (OSError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not load saved price history: {exc}")
        return

    ticker_prices = prices.loc[prices["Ticker"] == ticker].copy()
    if ticker_prices.empty:
        st.warning(
            f"No saved price history is available for {ticker}. "
            "Check `data/data_quality_report.csv` after running the downloader."
        )
        return

    try:
        latest = rate_ticker(ticker_prices)
    except ValueError as exc:
        st.error(f"Could not calculate the rating for {ticker}: {exc}")
        return
    if latest.empty:
        st.warning(f"No usable dated price rows are available for {ticker}.")
        return

    result = latest.iloc[-1]
    rating = str(result["rating"])
    reason = str(result["reasons"])
    short_reason = reason.partition(" Values:")[0].strip()
    rating_date = pd.Timestamp(latest.index[-1])

    st.subheader(f"{companies[ticker]} ({ticker})" if companies[ticker] else ticker)
    show_rating(rating)
    st.write(short_reason)

    adjusted_close = pd.to_numeric(result.get("Adj_Close"), errors="coerce")
    if pd.notna(adjusted_close):
        st.metric("Latest adjusted close", f"${adjusted_close:,.2f}")
    st.caption(f"Rating date: {rating_date:%d %b %Y} - Latest saved market session")

    chart_prices = ticker_prices.loc[:, ["Date", "Adj_Close"]].copy()
    chart_prices["Date"] = pd.to_datetime(chart_prices["Date"], errors="coerce")
    chart_prices["Adj_Close"] = pd.to_numeric(
        chart_prices["Adj_Close"], errors="coerce"
    )
    chart_prices = (
        chart_prices.dropna(subset=["Date", "Adj_Close"])
        .sort_values("Date")
        .drop_duplicates("Date", keep="last")
        .set_index("Date")
    )

    st.subheader("Adjusted close history")
    st.caption("Daily prices from the saved data, shown for historical context.")
    if chart_prices.empty:
        st.info("There are no valid adjusted-close values to plot for this stock.")
    else:
        st.line_chart(chart_prices[["Adj_Close"]])

    st.caption("Ratings follow the project's frozen YOLO strategy and use saved data only.")


if __name__ == "__main__":
    main()
