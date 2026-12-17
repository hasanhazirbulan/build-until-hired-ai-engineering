# Architecture

```mermaid
flowchart LR
    Seed["Seed 42 fixture"] --> ETL["Transactional inserts"]
    ETL --> SQL["Read-only SQLite"]
    SQL --> Reports["SQL aggregates and SciPy"]
    Reports --> UI["Streamlit and exports"]
```

Customers have many orders. Orders and products connect through order items. The line item stores the historical unit price. Foreign keys and checks apply during load, and a SQLite savepoint rolls back the full batch on failure. The app opens a fresh in-memory database for a cached report.

The analysis interfaces are predefined Python functions. `get_revenue_by_category` accepts an optional category, `get_monthly_sales` accepts a year, and `calculate_correlation` accepts paired values and an allowed method. The search surface has no raw SQL input.
