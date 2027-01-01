from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "warehouse.duckdb"

con = duckdb.connect(str(DB))

print(con.execute("describe fact_invoice_lines").fetchdf())

"""gross vs net by line type"""

print(con.execute("""SELECT line_type,
    Count(*) AS lines,
    SUM(quantity) AS units,
    ROUND(SUM(revenue),2) AS revenue
    FROM fact_invoice_lines
    GROUP BY line_type
    ORDER BY lines DESC""").fetchdf())

"""net demand per product"""

print(con.execute("""SELECT f.stock_code,
    p.description,
        ROUND(SUM(CASE WHEN f.line_type = 'sale' THEN f.revenue ELSE 0 END),2) AS gross_revenue,
        ROUND(SUM(f.revenue),2) AS net_revenue,
        SUM(f.quantity) AS net_quantity,
        COUNT(DISTINCT CASE WHEN f.line_type = 'sale' THEN f.invoice END) AS sale_invoices
    FROM fact_invoice_lines f
    JOIN dim_product p ON f.stock_code = p.stock_code
    WHERE f.line_type IN ('sale','cancellation','adjustment')
    GROUP BY f.stock_code, p.description
    ORDER BY net_revenue DESC
    LIMIT 10""").fetchdf())

"net demand per product table"

con.execute("""
        CREATE OR REPLACE TABLE mart_product_net_demand AS
        SELECT f.stock_code,
            ROUND(SUM(CASE WHEN f.line_type = 'sale' THEN f.revenue ELSE 0 END),2) AS gross_revenue,
            ROUND(SUM(f.revenue),2) AS net_revenue,
            SUM(CASE WHEN f.line_type = 'sale' THEN f.quantity ELSE 0 END) AS gross_units,
            SUM(f.quantity) AS net_units,
            COUNT(CASE WHEN f.line_type = 'sale' THEN f.invoice END) AS sale_invoices,
            COUNT(CASE WHEN f.line_type = 'cancellation' THEN f.invoice END) AS cancellation_invoices
            FROM fact_invoice_lines f
            JOIN dim_product p ON f.stock_code = p.stock_code
            WHERE f.line_type IN ('sale','cancellation','adjustment')
            AND NOT p.is_non_product
            GROUP BY f.stock_code""")

print(con.execute("""
        SELECT COUNT(*) AS products,
               SUM(gross_revenue) AS gross_total,
               SUM(net_revenue) AS net_total
        FROM mart_product_net_demand                
        """).fetchdf())