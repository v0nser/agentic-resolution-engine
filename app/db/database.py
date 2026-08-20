"""SQLite Database Manager."""

import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from typing import Generator
from app.core.logging import get_logger

logger = get_logger(__name__)


class Database:
    """Thread-safe SQLite connection and schema manager."""

    def __init__(self, db_path: str = "data/app.db"):
        self.db_path = db_path
        self._ensure_dir()

    def _ensure_dir(self) -> None:
        """Ensure parent directory of database exists."""
        parent = Path(self.db_path).parent
        parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for SQLite connection with row factory."""
        self._ensure_dir()
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database transaction failed: {e}")
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        """Initialize SQLite database tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Orders table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    amount REAL NOT NULL,
                    currency TEXT NOT NULL DEFAULT 'USD',
                    payment_last4 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    delivered_at TEXT
                );
                """
            )

            # Refunds table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS refunds (
                    refund_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    reason TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(order_id)
                );
                """
            )

            # Audit logs table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_logs (
                    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    input_summary TEXT NOT NULL,
                    output_summary TEXT NOT NULL,
                    blocked INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                """
            )

            logger.info("Database schema verified and initialized.")

    def reset_database(self) -> None:
        """Drop tables and re-initialize (for test/reset)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DROP TABLE IF EXISTS audit_logs;")
            cursor.execute("DROP TABLE IF EXISTS refunds;")
            cursor.execute("DROP TABLE IF EXISTS orders;")
        self.init_schema()
        logger.info("Database reset successfully.")
