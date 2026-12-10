# Stock Universe Source Record

## Dataset

- **Data source:** DataHub Core S&P 500 Companies, constituents resource.
- **Source page:** https://datahub.io/core/s-and-p-500-companies
- **Source URL:** https://datahub.io/core/s-and-p-500-companies/r/constituents.csv
- **Upstream extraction source:** Wikipedia, [List of S&P 500 companies](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies), as identified by DataHub.
- **Capture date:** 2026-12-10 (the downloadable CSV was fetched for this capture on this date).
- **Source last-modified date:** 2026-12-07 (HTTP Last-Modified metadata on the downloadable CSV).
- **License / terms:** CC BY-SA 4.0, as listed by DataHub. DataHub says the dataset is derived from Wikipedia and that reuse should credit Wikipedia's “List of S&P 500 companies” and share derived data under the same license.
- **Number of stocks:** 77 data rows in data/universe.csv (header excluded).

## Filtering and column mapping

Selected rows where the exact source field GICS Sector equals Financials. Copied the source values without normalizing ticker symbols or company names:

| data/universe.csv column | Source column |
|---|---|
| ticker | Symbol |
| company_name | Security |
| sector | GICS Sector |
| sub_industry | GICS Sub-Industry |

The source file has 503 constituent-security rows. The filtered rows contain no missing ticker values, no duplicate ticker symbols, and no blank company names.

## Count discrepancy

DataHub's page summary says there are 76 Financials securities. Filtering the downloadable constituents.csv by exact equality produces 77 rows. DataHub's downloadable sector-counts.csv also reports 77. Both downloadable files were last modified on 2026-12-07. This CSV uses the 77 rows from the downloadable constituents file; the page-summary discrepancy is recorded here rather than silently changing the result.

## Limitations

- DataHub identifies Wikipedia as the extraction source and says it checks the list daily; the capture is a point-in-time snapshot.
- The source lists constituent securities, not necessarily one row per distinct company; it notes that multiple share classes can appear.
- Applying a current constituent list to historical backtests can create survivorship bias. Keep this capture date and disclose that limitation when using the list for historical testing.
- Ticker symbols are preserved as listed by the source. Any differences between source symbols and a market-data provider's accepted symbols should be documented separately; this file does not alter them.

## Reproduction notes

Downloaded the constituents.csv resource at the source URL on 2026-12-10, selected rows using GICS Sector == Financials, and mapped the four source columns shown above. No rows or ticker symbols were manually added, removed, or renamed.
