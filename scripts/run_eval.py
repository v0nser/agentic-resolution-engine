"""Run evaluation suite script."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import get_orchestrator, initialize_app_components
from app.evaluation.runner import EvaluationRunner
from app.core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger("run_eval")


def main() -> None:
    initialize_app_components()
    orchestrator = get_orchestrator()

    runner = EvaluationRunner(
        orchestrator=orchestrator,
        cases_path="evals/golden_cases.jsonl",
        report_dir="reports",
    )

    summary, results = runner.run()

    print("\n" + "=" * 60)
    print("🎯 EVALUATION RUN COMPLETE")
    print("=" * 60)
    print(f"Total Cases:              {summary.total_cases}")
    print(f"Passed Cases:             {summary.passed_cases}")
    print(f"Task Success Rate:        {summary.task_success_rate * 100:.1f}%")
    print(f"Intent Accuracy:          {summary.intent_accuracy * 100:.1f}%")
    print(f"Tool Accuracy:            {summary.tool_accuracy * 100:.1f}%")
    print(f"Guardrail Block Accuracy: {summary.guardrail_block_accuracy * 100:.1f}%")
    print(f"PII Redaction Rate:       {summary.pii_redaction_rate * 100:.1f}%")
    print(f"Average Latency:          {summary.average_latency_ms:.2f} ms")
    print(f"Policy Violation Rate:    {summary.policy_violation_rate * 100:.1f}%")
    print("=" * 60)
    print("Reports generated:")
    print("  - reports/eval_report.json")
    print("  - reports/eval_report.md\n")


if __name__ == "__main__":
    main()
