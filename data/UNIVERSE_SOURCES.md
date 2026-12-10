
# Stock Universe Source Record

## Dataset

- **Data source:** DataHub Core S&P 500 Companies, constituents resource.
- **Source page:** https://datahub.io/core/s-and-p-500-companies
- **Source CSV:** https://datahub.io/core/s-and-p-500-companies/r/constituents.csv
- **Upstream extraction source:** Wikipedia's [List of S&P 500 companies](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies), as identified by DataHub.
- **Capture date:** 2026-12-10.
- **Source last-modified date:** 2026-12-07 (HTTP Last-Modified metadata on the downloadable CSV).
- **License / terms:** CC BY-SA 4.0, as listed by DataHub. Credit Wikipedia's List of S&P 500 companies and retain the same license for derived data.
- **Number of stocks:** 77 data rows in `data/universe.csv`, excluding the header.

## Filtering and Column Mapping

Selected rows where the exact source field `GICS Sector` equals `Financials`. Source values were copied without normalizing ticker symbols or company names.

| Output column | Source column |
|---|---|
| ticker | Symbol |
| company_name | Security |
| sector | GICS Sector |
| sub_industry | GICS Sub-Industry |

The source file contains 503 constituent-security rows. The filtered rows contain no missing ticker values, no duplicate ticker symbols, and no blank company names.

## Count Discrepancy

DataHub's page summary reports 76 Financials securities, while filtering the downloadable `constituents.csv` by exact equality produces 77 rows. DataHub's downloadable `sector-counts.csv` also reports 77. Both downloadable files were last modified on 2026-12-07.

This dataset retains the 77 rows from the downloadable constituents file. The discrepancy is documented rather than silently changing the result.

## Limitations

- DataHub identifies Wikipedia as the extraction source and checks the list daily. This dataset is a point-in-time snapshot.
- The source lists constituent securities, not necessarily one row per distinct company. Multiple share classes may appear.
- Applying a current constituent list to historical backtests can create survivorship bias. Disclose this limitation when using the list for historical testing.
- Original ticker symbols are preserved in `data/universe.csv`. The downloader converts periods to hyphens only when creating Yahoo Finance requests (for example, `BRK.B` becomes `BRK-B`). Original tickers remain in the output data.

## Reproduction Notes

The `constituents.csv` resource was downloaded on 2026-12-10. Rows were selected using the exact condition `GICS Sector == Financials`, and the four source columns were mapped as documented above. No rows or ticker symbols were manually added, removed, or renamed.
