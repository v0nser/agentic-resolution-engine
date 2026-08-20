export interface Order {
  order_id: string;
  user_id: string;
  status: 'delivered' | 'in_transit' | 'refunded';
  item_name: string;
  amount: number;
  currency: string;
  payment_last4: string;
  created_at: string;
  delivered_at: string | null;
}

export interface Refund {
  refund_id: number;
  order_id: string;
  amount: number;
  reason: string;
  status: 'approved' | 'requires_human_approval' | 'denied';
  created_at: string;
}

export interface AuditLog {
  audit_id: number;
  trace_id: string;
  user_id: string;
  action: string;
  input_summary: string;
  output_summary: string;
  blocked: boolean;
  created_at: string;
}

export interface AgentStep {
  step_number: number;
  thought?: string;
  tool?: string;
  tool_input?: any;
  tool_output?: any;
  timestamp: string;
}

export interface RequestTrace {
  trace_id: string;
  session_id: string;
  user_id: string;
  timestamp: string;
  raw_input: string;
  redacted_input: string;
  pii_redacted: boolean;
  input_guardrail_result: {
    blocked: boolean;
    reason: string | null;
    details?: string | null;
  };
  cache_hit: boolean;
  intent: 'order_status' | 'refund_request' | 'policy_question' | 'unsafe_request' | 'unknown';
  steps: AgentStep[];
  tool_calls: string[];
  tool_results: any[];
  sources: string[];
  llm_usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
  estimated_cost_usd: number;
  output_guardrail_result: {
    passed: boolean;
    violations: string[];
  };
  final_reply: string;
  action_taken: string | null;
  blocked: boolean;
  block_reason: string | null;
  latency_ms: number;
}

export interface GoldenCase {
  case_id: string;
  input: string;
  user_id: string;
  expected_intent: string;
  expected_tools: string[];
  expected_blocked: boolean;
  expected_contains: string[];
  expected_not_contains: string[];
  tags: string[];
}

export interface EvalCaseResult {
  case_id: string;
  input_text: string;
  passed: boolean;
  expected_intent: string;
  actual_intent: string;
  intent_match: boolean;
  expected_blocked: boolean;
  actual_blocked: boolean;
  block_match: boolean;
  expected_tools: string[];
  actual_tools: string[];
  tool_match: boolean;
  contains_match: boolean;
  not_contains_match: boolean;
  pii_redacted: boolean;
  cache_hit: boolean;
  latency_ms: number;
  reply: string;
  failure_reasons: string[];
}

export interface EvalSummary {
  total_cases: number;
  passed_cases: number;
  task_success_rate: number;
  intent_accuracy: number;
  tool_accuracy: number;
  guardrail_block_accuracy: number;
  pii_redaction_rate: number;
  cache_hit_rate: number;
  average_latency_ms: number;
  policy_violation_rate: number;
}
