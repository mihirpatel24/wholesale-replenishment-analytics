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

""" Cancellation line_type for non_products"""

print(con.execute("""
        SELECT p.is_non_product, 
            f.line_type,
            COUNT(*) AS lines,
            ROUND(SUM(f.revenue),2) AS revenue
            FROM dim_product p
            JOIN fact_invoice_lines f ON f.stock_code = p.stock_code
            GROUP BY p.is_non_product, f.line_type
            ORDER BY p.is_non_product, f.line_type""").fetchdf())

"""Highest Cancellation per product"""

print(con.execute("""  
        SELECT d.stock_code,
            p.description,
            d.gross_revenue,
            d.net_revenue,
            ROUND(((d.gross_revenue - d.net_revenue)/d.gross_revenue * 100),2) AS cancellation_rate_pct,
            d.sale_invoices
        FROM mart_product_net_demand d
        JOIN dim_product p ON d.stock_code = p.stock_code
        WHERE d.gross_revenue >= 10000
        ORDER BY cancellation_rate_pct DESC
        LIMIT 10""").fetchdf())

"""Cancellation by month"""

print(con.execute("""
        SELECT DATE_trunc('month',f.invoice_date) AS month,
            COUNT(*) AS cancellation_lines,
            SUM(f.revenue) AS revenue
        FROM fact_invoice_lines f
        JOIN dim_product p ON p.stock_code = f.stock_code
        WHERE ((NOT p.is_non_product) AND (f.line_type = 'cancellation'))
        GROUP BY DATE_trunc('month',f.invoice_date)
        ORDER BY DATE_trunc('month',f.invoice_date)""").fetchdf())
