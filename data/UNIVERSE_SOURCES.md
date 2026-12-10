# Stock Universe Source Record

- Source: DataHub Core S&P 500 Companies, constituents resource.
- Source page: https://datahub.io/core/s-and-p-500-companies
- Source CSV: https://datahub.io/core/s-and-p-500-companies/r/constituents.csv
- Upstream extraction source: Wikipedia's List of S&P 500 companies, as identified by DataHub.
- Capture date recorded in Kellie's PR: 2026-12-10.
- Source last-modified date recorded in Kellie's PR: 2026-12-07.
- License/terms: CC BY-SA 4.0, as listed by DataHub.
- Filter: exact `GICS Sector == Financials`.
- Result: 77 rows, all with sector `Financials`.
- Columns: ticker, company_name, sector, sub_industry.

## Count discrepancy
DataHub's page summary reports 76 Financials securities, while filtering its downloadable
constituents CSV and its sector-counts file yields 77. Kellie's PR documents this discrepancy.

## Limitations
This is a point-in-time constituent snapshot. Applying today's constituents to historical
backtests can create survivorship bias. Multiple share classes may appear. Tickers are
preserved as submitted; the downloader converts periods to hyphens only for Yahoo Finance
requests (for example, BRK.B becomes BRK-B), while retaining the original ticker in outputs.

Source record copied from the documentation submitted in GitHub PR #5; verify the PR is
merged before treating the files as part of the repository's main branch.
