
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "tickets.db"


def create_table():
    """Create the tickets table if it does not already exist."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_message TEXT NOT NULL,
                intent TEXT,
                sentiment TEXT,
                status TEXT DEFAULT 'Open',
                created_at TEXT
            )
        """)



def create_ticket(customer_message, intent, sentiment):
    create_table()

    with sqlite3.connect(DB_PATH) as connection:

        # Check for an existing active ticket
        cursor = connection.execute("""
            SELECT id
            FROM tickets
            WHERE customer_message = ?
            AND intent = ?
            AND sentiment = ?
            AND status IN ('Open', 'In Progress')
            ORDER BY id DESC
            LIMIT 1
        """, (
            customer_message,
            intent,
            sentiment
        ))

        existing_ticket = cursor.fetchone()

        # Reuse existing ticket instead of creating a duplicate
        if existing_ticket:
            return existing_ticket[0]

        # Create a new ticket if no active duplicate exists
        cursor = connection.execute("""
            INSERT INTO tickets
            (customer_message, intent, sentiment, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            customer_message,
            intent,
            sentiment,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        return cursor.lastrowid



def get_all_tickets():
    """Return all tickets, newest first."""
    create_table()

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            SELECT id, customer_message, intent,
                   sentiment, status, created_at
            FROM tickets
            ORDER BY id DESC
        """)

        return cursor.fetchall()


def update_ticket_status(ticket_id, new_status):
    """Update a ticket's status."""
    create_table()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            UPDATE tickets
            SET status = ?
            WHERE id = ?
        """, (new_status, ticket_id))
