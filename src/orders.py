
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
