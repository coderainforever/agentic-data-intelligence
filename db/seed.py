"""Creates and seeds a sample SQLite database for development."""
import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = "db/sample.db"


def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS customers;
        DROP TABLE IF EXISTS products;

        CREATE TABLE customers (
            id          INTEGER PRIMARY KEY,
            name        TEXT NOT NULL,
            email       TEXT,
            country     TEXT,
            created_at  TEXT
        );

        CREATE TABLE products (
            id       INTEGER PRIMARY KEY,
            name     TEXT NOT NULL,
            category TEXT,
            price    REAL
        );

        CREATE TABLE orders (
            id          INTEGER PRIMARY KEY,
            customer_id INTEGER REFERENCES customers(id),
            product_id  INTEGER REFERENCES products(id),
            quantity    INTEGER,
            total       REAL,
            status      TEXT,
            order_date  TEXT
        );
    """)

    countries = ["US", "UK", "DE", "FR", "CA", None]
    for i in range(1, 101):
        cur.execute(
            "INSERT INTO customers VALUES (?,?,?,?,?)",
            (
                i,
                f"Customer {i}",
                f"customer{i}@example.com" if i % 10 != 0 else None,  # 10% nulls
                random.choice(countries),
                (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))).isoformat(),
            ),
        )

    categories = ["Electronics", "Clothing", "Food", "Books"]
    for i in range(1, 21):
        cur.execute(
            "INSERT INTO products VALUES (?,?,?,?)",
            (i, f"Product {i}", random.choice(categories), round(random.uniform(5, 500), 2)),
        )

    statuses = ["completed", "completed", "completed", "pending", "refunded"]
    for i in range(1, 301):
        qty = random.randint(1, 10)
        product_id = random.randint(1, 20)
        cur.execute("SELECT price FROM products WHERE id=?", (product_id,))
        price = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
            (
                i,
                random.randint(1, 100),
                product_id,
                qty,
                round(qty * price, 2) if i % 20 != 0 else None,  # 5% null totals
                random.choice(statuses),
                (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))).isoformat(),
            ),
        )

    conn.commit()
    conn.close()
    print(f"Database seeded at {DB_PATH}")


if __name__ == "__main__":
    seed()
