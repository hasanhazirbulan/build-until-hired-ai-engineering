"""Load relational batches atomically using bound SQL values."""

INSERTS = (
    ("customers", "INSERT INTO customers VALUES (?, ?, ?)"),
    ("products", "INSERT INTO products VALUES (?, ?, ?, ?)"),
    ("orders", "INSERT INTO orders VALUES (?, ?, ?)"),
    ("order_items", "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)"),
)


def load_records(connection, records):
    connection.execute("SAVEPOINT insightlab_load")
    try:
        for table, insert in INSERTS:
            connection.executemany(insert, records[table])
    except BaseException:
        connection.execute("ROLLBACK TO insightlab_load")
        connection.execute("RELEASE insightlab_load")
        raise
    connection.execute("RELEASE insightlab_load")
