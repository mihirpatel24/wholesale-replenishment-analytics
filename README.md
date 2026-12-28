# Wholesale Demand & Replenishment Analytics

An end-to-end analytics project that turns 1.07M real wholesale transaction
lines into demand forecasts, ABC-XYZ product segmentation, and a tested
replenishment policy (reorder point + safety stock).

**Status:** Phase 1 complete — ingestion & data quality. Phase 2 (DuckDB warehouse) next.

## Business questions
1. Which SKUs drive revenue, and how concentrated is demand? (ABC)
2. Which SKUs are predictable vs erratic? (XYZ)
3. How much demand is lost to returns and cancellations, and where?
4. What reorder point and safety stock would each A/B SKU need at a 95%
   service level?
5. How would that policy have performed historically — fill rate, stockout
   days, average inventory value?

## Data
UCI Online Retail II (Chen, 2012), CC BY 4.0 — 1,067,371 invoice lines,
Dec 2009–Dec 2011, from a UK online retailer with many wholesale customers.
Raw data is not committed to this repo; it is fetched by script (Phase 1).

## Stack
Python (pandas) · DuckDB + SQL · Power BI

## Roadmap
- [x] Phase 1: Ingestion & data-quality report
- [ ] Phase 2: Star-schema warehouse (DuckDB)
- [ ] Phase 3: Demand analysis (ABC-XYZ, returns/cancellations)
- [ ] Phase 4: Forecasting baselines with backtesting
- [ ] Phase 5: Replenishment policy + simulation
- [ ] Phase 6: Power BI dashboard + findings write-up

## Phase 1 findings (data quality)

- The two source sheets overlap 2010-12-01 to 2010-12-09; those
  22,523 rows appear in both sheets. Combined with within-sheet
  duplicates, 34,335 exact duplicate rows were removed
  (1,067,371 -> 1,033,036).
- Customer ID is missing on 22.8% of lines; rows are kept for
  demand analysis and flagged with `has_customer`.
- 19,104 cancellation lines, 3,388 adjustment lines
  (damages/receiving corrections/samples), 4,288 non-product
  lines (postage, fees, manual entries) and 6 bad-debt
  accounting lines are labelled via `line_type`, not deleted.
- Cleaned data is saved as parquet for fast loading;
  see docs/data_dictionary.md.
