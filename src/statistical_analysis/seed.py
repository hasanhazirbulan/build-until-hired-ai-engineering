"""Generate a deterministic, entirely synthetic sales fixture."""

from datetime import date, timedelta
from random import Random

from .database import connect, initialize
from .etl import load_records

CATEGORIES = ("Books", "Electronics", "Home", "Outdoor", "Stationery")
REGIONS = ("Central", "Coastal")


def sample_records(seed=42):
    rng = Random(seed)
    customers = [(i, f"Customer {i:03}", REGIONS[i % 2]) for i in range(1, 201)]
    products = [(i, f"Product {i:02}", CATEGORIES[(i - 1) % 5], rng.randint(500, 30_000))
                for i in range(1, 51)]
    orders = [(i, rng.randint(1, 185),
               (date(2025, 1, 1) + timedelta(days=rng.randrange(365))).isoformat())
              for i in range(1, 1001)]
    items = []
    for order_id, _, _ in orders:
        for _ in range(2 + order_id % 2):
            product_id, _, _, price = rng.choice(products)
            items.append((len(items) + 1, order_id, product_id, rng.randint(1, 5), price))
    return dict(customers=customers, products=products, orders=orders, order_items=items)


def demo_database(seed=42):
    connection = connect()
    try:
        initialize(connection)
        load_records(connection, sample_records(seed))
        connection.execute("PRAGMA query_only = ON")
    except BaseException:
        connection.close()
        raise
    return connection
