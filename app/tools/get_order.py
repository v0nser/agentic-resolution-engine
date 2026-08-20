"""Get Order Tool."""

from typing import Any
from app.tools.base import BaseTool, ToolDefinition
from app.db.database import Database
from app.db.queries import get_order_by_id
from app.core.logging import get_logger

logger = get_logger(__name__)


class GetOrderTool(BaseTool):
    """Retrieves order details by order_id from SQLite database."""

    def __init__(self, db: Database):
        self.db = db

    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="get_order",
            description="Looks up customer order status, item details, amount, and shipping progress by order ID.",
            parameters={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The unique order identifier (e.g. 'A1001', 'A1002').",
                    }
                },
                "required": ["order_id"],
            },
        )

    def execute(self, order_id: str, **kwargs: Any) -> dict[str, Any]:
        """Execute order lookup."""
        clean_id = order_id.strip().upper()
        logger.info(f"Executing get_order for order_id: '{clean_id}'")
        order = get_order_by_id(self.db, clean_id)

        if not order:
            return {
                "error": f"Order '{clean_id}' was not found in our system.",
                "found": False,
            }

        return {
            "found": True,
            "order_id": order["order_id"],
            "status": order["status"],
            "item_name": order["item_name"],
            "amount": order["amount"],
            "currency": order["currency"],
            "payment_last4": order["payment_last4"],
            "created_at": order["created_at"],
            "delivered_at": order.get("delivered_at"),
        }
