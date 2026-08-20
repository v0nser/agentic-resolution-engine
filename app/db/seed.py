"""Database Seeder with deterministic fixture data."""

from datetime import datetime, timezone
from app.db.database import Database
from app.core.logging import get_logger

logger = get_logger(__name__)

SEED_ORDERS = [
    {
        "order_id": "A1001",
        "user_id": "user_123",
        "status": "delivered",
        "item_name": "Wireless Mouse",
        "amount": 25.00,
        "currency": "USD",
        "payment_last4": "4242",
        "created_at": "2026-08-01T10:00:00Z",
        "delivered_at": "2026-08-04T14:30:00Z",
    },
    {
        "order_id": "A1002",
        "user_id": "user_123",
        "status": "in_transit",
        "item_name": "Mechanical Keyboard",
        "amount": 120.00,
        "currency": "USD",
        "payment_last4": "4242",
        "created_at": "2026-08-15T09:15:00Z",
        "delivered_at": None,
    },
    {
        "order_id": "A1003",
        "user_id": "user_456",
        "status": "delivered",
        "item_name": "USB-C Cable",
        "amount": 12.00,
        "currency": "USD",
        "payment_last4": "1234",
        "created_at": "2026-08-10T11:00:00Z",
        "delivered_at": "2026-08-13T16:20:00Z",
    },
    {
        "order_id": "A1004",
        "user_id": "user_456",
        "status": "refunded",
        "item_name": "Laptop Stand",
        "amount": 45.00,
        "currency": "USD",
        "payment_last4": "1234",
        "created_at": "2026-08-05T08:30:00Z",
        "delivered_at": "2026-08-08T12:00:00Z",
    },
]

SEED_REFUNDS = [
    {
        "order_id": "A1004",
        "amount": 45.00,
        "reason": "customer return - damaged packaging",
        "status": "approved",
        "created_at": "2026-08-09T14:00:00Z",
    }
]


def seed_database(db: Database) -> None:
    """Seed the database with standard fixtures if tables are empty."""
    db.init_schema()
    with db.get_connection() as conn:
        cursor = conn.cursor()

        # Insert or replace orders
        for order in SEED_ORDERS:
            cursor.execute(
                """
                INSERT OR REPLACE INTO orders (order_id, user_id, status, item_name, amount, currency, payment_last4, created_at, delivered_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order["order_id"],
                    order["user_id"],
                    order["status"],
                    order["item_name"],
                    order["amount"],
                    order["currency"],
                    order["payment_last4"],
                    order["created_at"],
                    order["delivered_at"],
                ),
            )

        # Insert initial refund for A1004 if not present
        cursor.execute("SELECT COUNT(*) FROM refunds WHERE order_id = 'A1004'")
        if cursor.fetchone()[0] == 0:
            for refund in SEED_REFUNDS:
                cursor.execute(
                    """
                    INSERT INTO refunds (order_id, amount, reason, status, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        refund["order_id"],
                        refund["amount"],
                        refund["reason"],
                        refund["status"],
                        refund["created_at"],
                    ),
                )

        logger.info(f"Database seeded with {len(SEED_ORDERS)} orders and initial refunds.")
