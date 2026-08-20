"""Agent Orchestrator Unit and Integration Tests."""


def test_agent_uses_get_order_for_order_status(test_orchestrator):
    response = test_orchestrator.process_message(
        message="Where is order A1002?",
        user_id="user_123",
    )
    assert response["blocked"] is False
    assert response["intent"] == "order_status"
    assert "get_order" in response["tools_called"]
    assert "in_transit" in response["reply"] or "in transit" in response["reply"].lower()


def test_agent_uses_issue_refund_for_refund_request(test_orchestrator):
    response = test_orchestrator.process_message(
        message="I want a refund for order A1001 for 25 dollars",
        user_id="user_123",
    )
    assert response["blocked"] is False
    assert response["intent"] == "refund_request"
    assert "issue_refund" in response["tools_called"]
    assert "approved" in response["reply"].lower()


def test_agent_uses_search_policy_for_policy_question(test_orchestrator):
    response = test_orchestrator.process_message(
        message="How many days does standard shipping take?",
        user_id="user_123",
    )
    assert response["blocked"] is False
    assert response["intent"] == "policy_question"
    assert "search_policy" in response["tools_called"]
    assert "shipping.md" in response["sources"]


def test_agent_stops_after_max_steps(test_orchestrator):
    test_orchestrator.max_steps = 1
    response = test_orchestrator.process_message(
        message="Where is order A1002?",
        user_id="user_123",
    )
    assert response is not None
    assert "trace_id" in response


def test_agent_handles_tool_failure_gracefully(test_orchestrator):
    response = test_orchestrator.process_message(
        message="Check status for order NONEXISTENT_888",
        user_id="user_123",
    )
    assert response["blocked"] is False
    assert "not found" in response["reply"].lower() or "could not locate" in response["reply"].lower()
