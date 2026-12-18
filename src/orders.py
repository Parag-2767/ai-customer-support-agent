
import sqlite3
from pathlib import Path

DB_PATH = Path("data/orders.db")


def create_orders_table():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                product TEXT NOT NULL,
                status TEXT NOT NULL,
                estimated_delivery TEXT,
                customer_email TEXT NOT NULL DEFAULT ''
            )
        """)

        # Safely upgrade an existing Day 8 database.
        columns = [
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        if "customer_email" not in columns:
            connection.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_email TEXT NOT NULL DEFAULT ''
            """)


def add_order(
    order_id,
    customer_name,
    product,
    status,
    estimated_delivery,
    customer_email
):
    create_orders_table()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT OR REPLACE INTO orders
            (order_id, customer_name, product, status,
             estimated_delivery, customer_email)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            customer_name,
            product,
            status,
            estimated_delivery,
            customer_email.strip().lower()
        ))


def get_order(order_id, customer_email):
    create_orders_table()

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT order_id, customer_name, product,
                   status, estimated_delivery
            FROM orders
            WHERE order_id = ?
            AND LOWER(customer_email) = ?
        """, (
            order_id.strip().upper(),
            customer_email.strip().lower()
        ))

        order = cursor.fetchone()

        return dict(order) if order else None
def initialize_demo_orders():
    """Create demo orders if they do not already exist."""

    create_orders_table()

    demo_orders = [
        (
            "ORD1001",
            "Rahul",
            "Laptop",
            "Shipped",
            "2026-12-20",
            "rahul@example.com"
        ),
        (
            "ORD1002",
            "Priya",
            "Headphones",
            "Processing",
            "2026-12-22",
            "priya@example.com"
        ),
        (
            "ORD1003",
            "Amit",
            "Smartphone",
            "Delivered",
            "2026-12-15",
            "amit@example.com"
        )
    ]

    with sqlite3.connect(DB_PATH) as connection:
        connection.executemany("""
            INSERT OR IGNORE INTO orders
            (order_id, customer_name, product, status,
             estimated_delivery, customer_email)
            VALUES (?, ?, ?, ?, ?, ?)
        """, demo_orders)