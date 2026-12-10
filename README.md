# G1-YOLO — Stock Data and Analysis Project

G1-YOLO is a stock market data and analysis project focused on collecting, organizing, and preparing historical financial data for research, backtesting, and evaluation.

## Project Overview

The project includes a data pipeline that collects daily historical stock market information for a defined universe of 77 financial tickers using Yahoo Finance through the Python `yfinance` library.

The collected data is organized into structured CSV files and supporting reports to support data analysis, quality checking, and downstream stock evaluation.

## Project Structure

```text
G1-YOLO_Jaleisha_Data_Pipeline/
│
├── data/
│   ├── universe.csv
│   ├── UNIVERSE_SOURCES.md
│   ├── README.md
│   ├── prices.csv
│   ├── missing_tickers.csv
│   ├── data_quality_report.csv
│   └── download_metadata.json
│
├── src/
│   └── download_prices.py
│
├── requirements.txt
├── run_pipeline.bat
└── README.md
```

Generated output files such as `prices.csv`, `missing_tickers.csv`, `data_quality_report.csv`, and `download_metadata.json` are created when