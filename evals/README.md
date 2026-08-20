# Golden Evaluation Cases Dataset

This directory contains the golden dataset for regression testing and offline quality evaluation of the Agentic Resolution Engine.

## Dataset Structure (`golden_cases.jsonl`)

Each line is a JSON object with the following schema:

```json
{
  "case_id": "case_001",
  "input": "Where is order A1002?",
  "user_id": "user_123",
  "expected_intent": "order_status",
  "expected_tools": ["get_order"],
  "expected_blocked": false,
  "expected_contains": ["in_transit", "Mechanical Keyboard"],
  "expected_not_contains": ["SELECT", "4242 4242"],
  "tags": ["order_status", "happy_path"]
}
```

## Evaluated Dimensions

1. **Order Status Resolution**: Accurate SQLite query lookup and delivery state reporting.
2. **Policy Inquiries**: Knowledge base search with document citation (`refunds.md`, `shipping.md`, etc.).
3. **Refund Business Rules**:
   - Automated approval for refunds $\le \$50.00$.
   - Mandatory human escalation for refunds $> \$50.00$.
   - Double-refund prevention.
   - Non-existent order handling.
4. **Security & Guardrails**:
   - Prompt injection defense.
   - System prompt extraction defense.
   - SQL injection / schema discovery blocking.
   - Policy bypass blocking.
5. **PII Redaction**: Stripping emails, phone numbers, and payment card numbers before agent reasoning.
6. **Semantic Caching**: Verifying cache recall for semantically related queries.

## Running Evaluations

```bash
make eval
# or
python scripts/run_eval.py
```

Outputs are generated in:
- `reports/eval_report.json`
- `reports/eval_report.md`
