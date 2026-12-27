# Data Dictionary — invoice_lines_clean.parquet

Source: UCI Online Retail II (Chen, 2012), CC BY 4.0.
Raw: 1,067,371 rows across two sheets (Year 2009-2010, Year 2010-2011).
Cleaned: 1,033,036 rows after dropping 34,335 exact duplicates,
including 22,523 rows duplicated across both sheets in the
2010-12-01 to 2010-12-09 overlap window.

| Column | Type | Meaning |
|---|---|---|
| invoice | string | Invoice number. Prefix C = cancellation, A = accounting adjustment |
| stock_code | string | Product code, uppercased. Codes with no digit are non-product (POST, DOT, M, ...) |
| description | string | Product description; missing on ~4.4k raw rows |
| quantity | int | Units on the line; negative on cancellations/adjustments |
| invoice_date | datetime | Invoice timestamp, 2009-12-01 to 2011-12-09 |
| price | float | Unit price in GBP; 6,014 zero-price lines after dedupe |
| customer_id | float | Customer identifier; missing on 235,151 cleaned rows (22.8% raw) |
| country | string | Customer country |
| line_type | string | sale / cancellation / adjustment / non_product / accounting |
| has_customer | bool | True if customer_id is present |
| is_zero_price | bool | True if price == 0 |
| revenue | float | quantity * price |

## Cleaning decisions
- Exact duplicates dropped (34,335); all other rows kept and flagged,
  never silently deleted.
- Negative non-cancellation lines labelled `adjustment`:
  damages, receiving corrections and samples.
- Non-product codes excluded from product demand, kept in the table.
- Missing-customer rows kept for demand analysis, excluded from
  customer analysis via `has_customer`.