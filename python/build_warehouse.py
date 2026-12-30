from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
parquet_path = (ROOT/"data"/"processed"/"invoice_lines_clean.parquet").as_posix()
db_path = (ROOT/"data"/"Processed"/"warehouse.duckdb").as_posix()

con = duckdb.connect(db_path)

con.execute(f"CREATE OR REPLACE VIEW invoice_lines AS SELECT * FROM read_parquet('{parquet_path}')")


"""dim_product"""

con.execute("""CREATE OR REPLACE TABLE dim_product AS
    SELECT stock_code, description, is_non_product
    FROM (
        SELECT stock_Code,
            TRIM(description) as description,
            NOT regexp_matches(stock_code,'[0-9]') as is_non_product,
            ROW_NUMBER() OVER(
                PARTITION BY stock_code
                ORDER BY COUNT(*) DESC
            ) AS rn
            FROM invoice_lines
            WHERE description IS NOT NULL
            GROUP BY stock_code, TRIM(description)
    )
    WHERE rn = 1""")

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
            WHERE country IS NOT NULL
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

