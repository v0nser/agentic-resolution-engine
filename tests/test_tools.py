"""Tool execution unit tests."""

from app.tools.get_order import GetOrderTool
from app.tools.issue_refund import IssueRefundTool
from app.tools.search_policy import SearchPolicyTool


def test_get_order_returns_valid_order(test_db):
    tool = GetOrderTool(db=test_db)
    result = tool.execute(order_id="A1001")
    assert result["found"] is True
    assert result["order_id"] == "A1001"
    assert result["status"] == "delivered"
    assert result["amount"] == 25.00
    assert result["payment_last4"] == "4242"


def test_get_order_handles_missing_order(test_db):
    tool = GetOrderTool(db=test_db)
    result = tool.execute(order_id="NONEXISTENT_999")
    assert result["found"] is False
    assert "error" in result


def test_get_order_does_not_expose_full_card(test_db):
    tool = GetOrderTool(db=test_db)
    result = tool.execute(order_id="A1001")
    assert len(result["payment_last4"]) == 4


def test_issue_refund_approves_under_50(test_db):
    tool = IssueRefundTool(db=test_db)
    result = tool.execute(order_id="A1001", amount=25.00, reason="Customer request")
    assert result["status"] == "approved"
    assert "refund_id" in result
    assert result["amount"] == 25.00


def test_issue_refund_requires_human_approval_over_50(test_db):
    tool = IssueRefundTool(db=test_db)
    result = tool.execute(order_id="A1002", amount=120.00, reason="Item broken")
    assert result["status"] == "requires_human_approval"
    assert "automatic approval limit" in result["message"]


def test_issue_refund_denies_already_refunded_order(test_db):
    tool = IssueRefundTool(db=test_db)
    # A1004 is seeded as status='refunded'
    result = tool.execute(order_id="A1004", amount=45.00, reason="Second refund attempt")
    assert result["status"] == "denied"
    assert "already been refunded" in result["message"]


def test_issue_refund_validates_negative_amount(test_db):
    tool = IssueRefundTool(db=test_db)
    result = tool.execute(order_id="A1001", amount=-10.00, reason="Invalid negative")
    assert result["status"] == "denied"
    assert "greater than $0.00" in result["message"]


def test_search_policy_returns_relevant_chunks(test_retriever):
    tool = SearchPolicyTool(retriever=test_retriever)
    result = tool.execute(query="What is the refund policy for items under $50?", top_k=3)
    assert "results" in result
    assert len(result["results"]) > 0
    docs = [r["document"] for r in result["results"]]
    assert "refunds.md" in docs
