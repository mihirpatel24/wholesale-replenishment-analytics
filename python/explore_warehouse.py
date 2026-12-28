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