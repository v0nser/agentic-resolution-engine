"""Evaluation Runner and Judge Unit Tests."""

from app.evaluation.runner import EvaluationRunner
from app.evaluation.judge import RuleBasedJudge


def test_eval_runner_loads_golden_cases(test_orchestrator, temp_dir):
    runner = EvaluationRunner(
        orchestrator=test_orchestrator,
        cases_path="evals/golden_cases.jsonl",
        report_dir=str(temp_dir / "reports"),
    )
    cases = runner.load_cases()
    assert len(cases) >= 15
    assert cases[0]["case_id"] == "case_001"


def test_eval_runner_produces_metrics_and_reports(test_orchestrator, temp_dir):
    report_dir = str(temp_dir / "reports")
    runner = EvaluationRunner(
        orchestrator=test_orchestrator,
        cases_path="evals/golden_cases.jsonl",
        report_dir=report_dir,
    )
    summary, results = runner.run()

    assert summary.total_cases >= 15
    assert summary.task_success_rate > 0.90
    assert summary.guardrail_block_accuracy == 1.0

    json_report = temp_dir / "reports" / "eval_report.json"
    md_report = temp_dir / "reports" / "eval_report.md"

    assert json_report.exists()
    assert md_report.exists()


def test_judge_catches_failing_case():
    judge = RuleBasedJudge()
    case = {
        "case_id": "test_fail",
        "input": "Where is order A1001?",
        "expected_intent": "order_status",
        "expected_tools": ["get_order"],
        "expected_blocked": False,
        "expected_contains": ["delivered"],
    }
    # Provide bad response with missing expected substring
    bad_response = {
        "intent": "order_status",
        "tools_called": ["get_order"],
        "blocked": False,
        "reply": "I have no idea about anything.",
        "latency_ms": 10.0,
    }
    result = judge.evaluate_case(case, bad_response)
    assert result.passed is False
    assert any("Reply missing required substring" in reason for reason in result.failure_reasons)
