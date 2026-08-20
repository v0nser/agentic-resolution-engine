"""Database query abstractions."""

from datetime import datetime, timezone
from typing import Any
from app.db.database import Database


def get_order_by_id(db: Database, order_id: str) -> dict[str, Any] | None:
    """Retrieve an order record by order_id (masks raw sensitive card numbers)."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT order_id, user_id, status, item_name, amount, currency,
                   payment_last4, created_at, delivered_at
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return dict(row)


def get_refund_for_order(db: Database, order_id: str) -> dict[str, Any] | None:
    """Retrieve existing refund record for an order if present."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT refund_id, order_id, amount, reason, status, created_at
            FROM refunds
            WHERE order_id = ? AND status = 'approved'
            ORDER BY refund_id DESC LIMIT 1
            """,
            (order_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return dict(row)


def create_refund(
    db: Database,
    order_id: str,
    amount: float,
    reason: str,
    status: str = "approved",
) -> int:
    """Insert a new refund record and update order status if approved."""
    created_at = datetime.now(timezone.utc).isoformat()
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO refunds (order_id, amount, reason, status, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (order_id, amount, reason, status, created_at),
        )
        refund_id = cursor.lastrowid or 0

        if status == "approved":
            cursor.execute(
                """
                UPDATE orders
                SET status = 'refunded'
                WHERE order_id = ?
                """,
                (order_id,),
            )
        return refund_id


def insert_audit_log(
    db: Database,
    trace_id: str,
    user_id: str,
    action: str,
    input_summary: str,
    output_summary: str,
    blocked: bool = False,
) -> int:
    """Insert structured audit log entry."""
    created_at = datetime.now(timezone.utc).isoformat()
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO audit_logs (trace_id, user_id, action, input_summary, output_summary, blocked, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                trace_id,
                user_id,
                action,
                input_summary[:500],
                output_summary[:500],
                1 if blocked else 0,
                created_at,
            ),
        )
        return cursor.lastrowid or 0


def get_all_orders(db: Database) -> list[dict[str, Any]]:
    """Retrieve all orders (for inspection/admin)."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT order_id, user_id, status, item_name, amount, currency,
                   payment_last4, created_at, delivered_at
            FROM orders
            ORDER BY created_at DESC
            """
        )
        return [dict(r) for r in cursor.fetchall()]


def get_all_refunds(db: Database) -> list[dict[str, Any]]:
    """Retrieve all refunds (for inspection/admin)."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT refund_id, order_id, amount, reason, status, created_at
            FROM refunds
            ORDER BY refund_id DESC
            """
        )
        return [dict(r) for r in cursor.fetchall()]


def get_audit_logs(db: Database, limit: int = 50) -> list[dict[str, Any]]:
    """Retrieve recent audit logs."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT audit_id, trace_id, user_id, action, input_summary, output_summary, blocked, created_at
            FROM audit_logs
            ORDER BY audit_id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(r) for r in cursor.fetchall()]
