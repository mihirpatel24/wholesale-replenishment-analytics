from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
parquet_path =  (ROOT / "data" / "processed" / "invoice_lines_clean.parquet").as_posix()

con = duckdb.connect()
con.execute(f"CREATE VIEW invoice_lines AS select * from read_parquet ('{parquet_path}')")

print(con.execute("select count(*) as rows_total from invoice_lines").fetchdf())

print(con.execute("""
        select line_type, count(*) as lines
        from invoice_lines
        GROUP BY line_type
        ORDER BY lines DESC
        """).fetchdf())

print(con.execute("select COUNT(distinct invoice) from invoice_lines").fetchdf())

"""Monthly Sales"""

print(con.execute("""SELECT DATE_TRUNC('month',invoice_date) AS month,
                COUNT(DISTINCT invoice) AS invoices,
                ROUND(SUM(revenue),2) AS revenue
                FROM invoice_lines
                WHERE line_type = 'sale'
                GROUP BY month
                ORDER BY month""" ).fetchdf())

"""Top 10 Products by Revenue"""

print(con.execute("""SELECT stock_code, description, 
        COUNT(DISTINCT invoice) AS invoices,
        SUM(quantity) AS units,
        ROUND(SUM(revenue),2) AS revenue
        FROM invoice_lines
        WHERE line_type = 'sale'
        GROUP BY stock_code, description
        ORDER BY revenue DESC
        LIMIT 10""").fetchdf())

"""Key Checks"""

print(con.execute("""
        SELECT COUNT(*) AS products, 
        SUM(CASE WHEN descriptions > 1 THEN 1 ELSE 0 END) AS multi_description
        FROM (
                SELECT stock_code, COUNT(DISTINCT description) AS descriptions
                FROM invoice_lines
                GROUP BY stock_code
        )
        """).fetchdf())

print(con.execute("""SELECT COUNT(*) AS Customers,
                SUM(CASE WHEN countries > 1 then 1 ELSE 0 END) AS multi_country
                FROM (
                        SELECT customer_id, COUNT(DISTINCT country) AS countries
                        FROM invoice_lines
                        WHERE customer_id IS NOT NULL
                        GROUP BY customer_id
                )""").fetchdf())

print(con.execute("""SELECT stock_code, description, COUNT(*) AS lines
                FROM invoice_lines
                WHERE stock_code IN (
                        SELECT stock_code FROM invoice_lines
                        GROUP BY stock_code
                        HAVING COUNT(DISTINCT description) > 1
                )
                GROUP BY stock_code, description
                ORDER BY stock_code, lines DESC
                LIMIT 30""").fetchdf())