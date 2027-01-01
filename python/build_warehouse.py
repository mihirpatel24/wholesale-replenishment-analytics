from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
parquet_path = (ROOT/"data"/"processed"/"invoice_lines_clean.parquet").as_posix()
db_path = (ROOT/"data"/"Processed"/"warehouse.duckdb").as_posix()

con = duckdb.connect(db_path)

con.execute(f"CREATE OR REPLACE VIEW invoice_lines AS SELECT * FROM read_parquet('{parquet_path}')")


"""dim_product"""

con.execute("""
    CREATE OR REPLACE TABLE dim_product AS
    SELECT codes.stock_code,
           COALESCE(best.description, 'UNKNOWN') AS description,
           NOT regexp_matches(codes.stock_code, '[0-9]') AS is_non_product
    FROM (SELECT DISTINCT stock_code FROM invoice_lines) AS codes
    LEFT JOIN (
        SELECT stock_code, description
        FROM (
            SELECT stock_code,
                   TRIM(description) AS description,
                   ROW_NUMBER() OVER (
                       PARTITION BY stock_code
                       ORDER BY COUNT(*) DESC
                   ) AS rn
            FROM invoice_lines
            WHERE description IS NOT NULL
            GROUP BY stock_code, TRIM(description)
        )
        WHERE rn = 1
    ) AS best
    ON codes.stock_code = best.stock_code
""")

print(con.execute("SELECT COUNT(*) AS products FROM dim_product").fetchdf())

"""dim_customer"""

con.execute("""CREATE OR REPLACE TABLE dim_customer AS
    SELECT customer_id, country
    FROM (
        SELECT customer_id, country,
            ROW_NUMBER() OVER(
                PARTITION BY customer_id
                ORDER BY COUNT(*) DESC
            ) AS rn
            FROM invoice_lines
            WHERE country IS NOT NULL AND NOT isnan(customer_id)
            GROUP BY customer_id, country
    )
    WHERE rn = 1""")

print(con.execute("SELECT COUNT(*) AS customers FROM dim_customer").fetchdf())

"""dim_date"""

con.execute("""CREATE OR REPLACE TABLE dim_date AS
    SELECT CAST(d AS DATE) AS date_key,
            YEAR(d) AS year,
            MONTH(d) AS month,
            MONTHNAME(d) AS month_name,
            QUARTER(d) AS quarter,
            DAYNAME(d) AS day_name,
            DAYOFWEEK(d) IN (0,6) AS is_weekend
        FROM generate_series(
            DATE '2009-12-01',
            DATE '2011-12-09',
            INTERVAL 1 DAY
        ) AS t(d)""")

print(con.execute("SELECT COUNT(*) AS days FROM dim_date").fetchdf())

print(con.execute("describe invoice_lines").fetchdf())

con.execute("""
    CREATE OR REPLACE TABLE fact_invoice_lines AS
    SELECT invoice,
           CAST(invoice_date AS DATE) AS date_key,
           invoice_date,
           stock_code,
           CASE WHEN isnan(customer_id) THEN NULL ELSE customer_id END AS customer_id,
           line_type,
           quantity,
           price,
           revenue,
           has_customer,
           is_zero_price
    FROM invoice_lines
""")

print(con.execute("SELECT COUNT(*) AS fact_rows FROM fact_invoice_lines").fetchdf())

print(con.execute("""
    SELECT COUNT(*) AS joined_rows,
           ROUND(SUM(f.revenue), 2) AS joined_revenue
    FROM fact_invoice_lines f
    JOIN dim_product p ON f.stock_code = p.stock_code
    JOIN dim_date d ON f.date_key = d.date_key
    WHERE f.line_type = 'sale'
""").fetchdf())