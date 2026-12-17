"""Read-only, predefined analytics over order-time prices in integer cents."""

from datetime import date


def _rows(connection, statement, parameters=()):
    return [dict(row) for row in connection.execute(statement, parameters)]


def get_revenue_by_category(connection, category=None):
    return _rows(connection, """
        SELECT p.category, SUM(i.quantity * i.unit_price_cents) AS revenue_cents
        FROM order_items i JOIN products p ON p.id = i.product_id
        WHERE (? IS NULL OR p.category = ?)
        GROUP BY p.category ORDER BY revenue_cents DESC, p.category
        """, (category, category))


def get_monthly_sales(connection, year=2025):
    start, end = date(year, 1, 1), date(year + 1, 1, 1)
    return _rows(connection, """
        WITH RECURSIVE months(month) AS (
            SELECT date(?) UNION ALL
            SELECT date(month, '+1 month') FROM months WHERE date(month, '+1 month') < date(?)
        ), totals AS (
            SELECT substr(o.ordered_on, 1, 7) AS month,
                   SUM(i.quantity * i.unit_price_cents) AS revenue_cents,
                   COUNT(DISTINCT o.id) AS orders
            FROM orders o JOIN order_items i ON i.order_id = o.id
            WHERE o.ordered_on >= ? AND o.ordered_on < ? GROUP BY 1
        ), series AS (
            SELECT substr(months.month, 1, 7) AS month,
                   COALESCE(t.revenue_cents, 0) AS revenue_cents, COALESCE(t.orders, 0) AS orders
            FROM months LEFT JOIN totals t ON t.month = substr(months.month, 1, 7)
        ), changes AS (
            SELECT *, LAG(revenue_cents) OVER (ORDER BY month) AS previous FROM series
        )
        SELECT month, revenue_cents, orders, revenue_cents - previous AS change_cents,
               100.0 * (revenue_cents - previous) / NULLIF(previous, 0) AS change_pct
        FROM changes ORDER BY month
        """, (start.isoformat(), end.isoformat(), start.isoformat(), end.isoformat()))


def top_customers(connection, limit=5):
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError("limit must be an integer between 1 and 200.")
    return _rows(connection, """
        WITH totals AS (
            SELECT c.id, c.name, SUM(i.quantity * i.unit_price_cents) AS revenue_cents
            FROM customers c JOIN orders o ON o.customer_id = c.id
            JOIN order_items i ON i.order_id = o.id GROUP BY c.id, c.name
        )
        SELECT *, RANK() OVER (ORDER BY revenue_cents DESC) AS revenue_rank,
               ROW_NUMBER() OVER (ORDER BY revenue_cents DESC, id) AS row_number
        FROM totals ORDER BY row_number LIMIT ?
        """, (limit,))


def customers_without_orders(connection):
    return _rows(connection, """
        SELECT c.id, c.name FROM customers c LEFT JOIN orders o ON o.customer_id = c.id
        WHERE o.id IS NULL ORDER BY c.id
        """)


def order_totals(connection):
    return _rows(connection, """
        SELECT o.id, c.region, SUM(i.quantity) AS units,
               SUM(i.quantity * i.unit_price_cents) AS revenue_cents
        FROM orders o JOIN customers c ON c.id = o.customer_id
        JOIN order_items i ON i.order_id = o.id GROUP BY o.id, c.region ORDER BY o.id
        """)
