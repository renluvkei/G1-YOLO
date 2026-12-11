# G1-YOLO

**Program:** YOLO: You Only Long Once

G1-YOLO is an educational project focused on stock market data analysis and stock evaluation.

**Educational Disclaimer:** This project is for educational purposes only and does not constitute financial advice or investment recommendations.

## Stock ratings interface

The Streamlit interface lets you choose a tracked Financials stock and view its latest rating and a short explanation. It uses the frozen rating logic in `src/signals.py` and the saved price data in `data/prices.csv`.

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

If price history has not been downloaded yet, run the data pipeline from the project folder:

```powershell
python src/download_prices.py
```

Start the interface:

```powershell
python -m streamlit run src/app.py
```

## Chart and rule-details dashboard

The static dashboard provides a ticker selector, adjusted-close chart, resistance, 50-day average, volume comparison, rating, rule results, and reasons. It uses the frozen `data/prices.csv` and the existing strategy rating logic; it does not download or change prices.

From the repository root, generate its ignored JSON file and serve the page:

```sh
python -m src.build_dashboard_data
python -m http.server 8000
```

Open <http://localhost:8000/dashboard.html>. The chart and rule details use the same frozen data snapshot as the official results. Confirm the snapshot with `sha256sum -c data/SHA256SUMS.txt`.
