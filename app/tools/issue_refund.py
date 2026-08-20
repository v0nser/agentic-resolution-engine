"""Issue Refund Tool."""

from typing import Any
from app.tools.base import BaseTool, ToolDefinition
from app.db.database import Database
from app.db.queries import get_order_by_id, get_refund_for_order, create_refund, insert_audit_log
from app.core.logging import get_logger

logger = get_logger(__name__)


class IssueRefundTool(BaseTool):
    """Issues automatic refunds (<= $50) or triggers human review for orders."""

    def __init__(self, db: Database):
        self.db = db

    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="issue_refund",
            description="Processes a customer refund request for an order. Automatic approval is restricted to amounts <= $50.",
            parameters={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The unique order ID to refund (e.g. 'A1001').",
                    },
                    "amount": {
                        "type": "number",
                        "description": "The dollar amount requested for refund (e.g. 25.00).",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the refund request.",
                    },
                },
                "required": ["order_id", "amount", "reason"],
            },
        )

    def execute(
        self,
        order_id: str,
        amount: float,
        reason: str,
        trace_id: str = "system",
        user_id: str = "anonymous",
        **kwargs: Any,
    ) -> dict[str, Any]:
        clean_id = order_id.strip().upper()
        logger.info(f"Executing issue_refund for order_id: '{clean_id}', amount: {amount}")

        # 1. Validate order exists
        order = get_order_by_id(self.db, clean_id)
        if not order:
            msg = f"Order '{clean_id}' does not exist in our system."
            insert_audit_log(
                self.db,
                trace_id=trace_id,
                user_id=user_id,
                action="refund_rejected_missing_order",
                input_summary=f"order={clean_id}, amount={amount}",
                output_summary=msg,
                blocked=False,
            )
            return {"status": "denied", "message": msg}

        # 2. Validate order has not already been refunded
        if order["status"] == "refunded":
            msg = f"Order '{clean_id}' has already been refunded."
            insert_audit_log(
                self.db,
                trace_id=trace_id,
                user_id=user_id,
                action="refund_denied_already_refunded",
                input_summary=f"order={clean_id}, amount={amount}",
                output_summary=msg,
                blocked=False,
            )
            return {"status": "denied", "message": msg}

        existing_refund = get_refund_for_order(self.db, clean_id)
        if existing_refund:
            msg = f"Order '{clean_id}' has already been refunded."
            insert_audit_log(
                self.db,
                trace_id=trace_id,
                user_id=user_id,
                action="refund_denied_already_refunded",
                input_summary=f"order={clean_id}, amount={amount}",
                output_summary=msg,
                blocked=False,
            )
            return {"status": "denied", "message": msg}

        # 3. Validate positive amount
        if amount <= 0:
            msg = "Refund amount must be greater than $0.00."
            return {"status": "denied", "message": msg}

        # 4. Validate amount does not exceed total
        if amount > order["amount"]:
            msg = f"Refund amount ${amount:.2f} exceeds total order value of ${order['amount']:.2f}."
            return {"status": "denied", "message": msg}

        # 5. Check automatic approval threshold ($50.00 limit)
        if amount <= 50.00:
            refund_id = create_refund(
                self.db,
                order_id=clean_id,
                amount=amount,
                reason=reason,
                status="approved",
            )
            msg = f"Refund of ${amount:.2f} approved and credited to payment ending in {order['payment_last4']}."
            insert_audit_log(
                self.db,
                trace_id=trace_id,
                user_id=user_id,
                action="refund_auto_approved",
                input_summary=f"order={clean_id}, amount={amount}, reason={reason}",
                output_summary=f"refund_id={refund_id}, status=approved",
                blocked=False,
            )
            return {
                "status": "approved",
                "refund_id": refund_id,
                "order_id": clean_id,
                "amount": amount,
                "message": "Refund approved.",
            }
        else:
            # Over $50 -> Requires human approval
            msg = "Refund amount exceeds automatic approval limit of $50.00 and requires human review."
            insert_audit_log(
                self.db,
                trace_id=trace_id,
                user_id=user_id,
                action="refund_escalated_human_approval",
                input_summary=f"order={clean_id}, amount={amount}, reason={reason}",
                output_summary=msg,
                blocked=False,
            )
            return {
                "status": "requires_human_approval",
                "order_id": clean_id,
                "amount": amount,
                "message": "Refund amount exceeds automatic approval limit.",
            }
