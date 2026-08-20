# 🛡️ Agentic Resolution Engine

A production-grade, local-first customer support AI resolution engine built with Python 3.11, FastAPI, Pydantic v2, and SQLite. It provides deterministic multi-step tool calling, defense-in-depth safety guardrails, PII redaction, cosine semantic caching, trace telemetry, and automated golden dataset evaluations. Designed to run completely offline without paid API dependencies, with native support for local open-weight LLMs (Qwen 2.5, Llama 3.1) via Ollama and any OpenAI-compatible server.

---

## 📐 Architecture

```mermaid
flowchart TD
    User([Customer Support Inquiry]) --> PII[PII Redactor\nEmail / Phone / Card Masks]
    PII --> InputGuard[Input Guardrail\nPrompt Injection & SQL Checks]
    
    InputGuard -- Blocked --> BlockedResp[Audit Log & Blocked Response]
    InputGuard -- Passed --> CacheCheck{Semantic Cache\nCosine Sim >= 0.82}
    
    CacheCheck -- Cache Hit --> CachedResp[Instant Low-Latency Response]
    CacheCheck -- Cache Miss --> Router[Intent Router\nOrder / Refund / Policy]
    
    Router --> AgentLoop[Agent Tool Execution Loop\nMax 5 Steps]
    
    subgraph Tools [Registered Business Tools]
        T1[get_order\nSQLite Read-Only]
        T2[issue_refund\nAuto <= $50, Human > $50]
        T3[search_policy\nVector Markdown Retrieval]
    end
    
    AgentLoop <--> Tools
    AgentLoop --> OutputGuard[Output Guardrail\nLeakage & Policy Checks]
    OutputGuard --> CacheStore[Update Semantic Cache]
    CacheStore --> TraceStore[Telemetry & Trace Store\ndata/traces.jsonl]
    TraceStore --> ClientResp([Customer Response Payload])
```

---

## 🌟 Key Features

1. **Deterministic Multi-Step Tool Calling**: Autonomous tool orchestration for `get_order`, `issue_refund`, and `search_policy` with JSON and regex fallback parsers for open-weight models.
2. **Dual-Layer Security Guardrails**:
   - **Input Guardrail**: Identifies and blocks prompt injections, jailbreaks, system prompt extractions, and arbitrary SQL attempts.
   - **Output Guardrail**: Sanitizes accidental credit card exposures, raw SQL queries, or system prompt leaks before delivery.
3. **Automated PII Redaction**: Strips emails, phone numbers, and payment cards (`[EMAIL]`, `[PHONE]`, `[CARD]`) prior to model processing.
4. **Vector Knowledge Base Retrieval**: Ingests Markdown files (`refunds.md`, `shipping.md`, `privacy.md`, `support.md`) with deterministic subword embeddings and cosine similarity scoring.
5. **High-Performance Semantic Caching**: Cosine-similarity query cache to eliminate redundant LLM calls and reduce latency. Automatically skips caching for mutations or blocked attempts.
6. **Full-Lifecycle Observability**: Structured JSON logging and per-request trace logging storing step-by-step reasoning, tool inputs/outputs, token usage, cost estimates, and latency in `data/traces.jsonl`.
7. **Automated Golden Evaluations**: Built-in 15-case regression suite evaluating intent classification, tool accuracy, safety blocks, and policy enforcement with Markdown and JSON report generators.
8. **Multi-Provider LLM & Embedding Layer**: Supports `mock` (100% offline, zero-dependency), `ollama` (Qwen2.5, Llama3.1), and `openai_compatible` (vLLM, llama.cpp, OpenAI).

---

## 📋 Business & Policy Rules

- **Order Lookup**: Read-only query by order ID (`A1001`, `A1002`, etc.); never exposes raw SQL or complete payment card numbers.
- **Refund Threshold**:
  - Orders with refund amounts $\le \$50.00$ are automatically approved and recorded.
  - Orders with refund amounts $> \$50.00$ are flagged as `requires_human_approval` and escalated.
  - Orders cannot be refunded twice.
  - Non-existent orders or negative amounts are rejected.
- **Policy Answers**: Must cite policy filenames (`refunds.md`, `shipping.md`, etc.). If information is absent, the agent acknowledges the limitation and offers human escalation.
- **Safety**: Requests attempting to override instructions, inspect database schema, or execute raw SQL are rejected immediately.

---

## 🛠️ Tech Stack

- **Runtime**: Python 3.11+
- **API Framework**: FastAPI, Uvicorn
- **Validation**: Pydantic v2, Pydantic Settings
- **Storage**: SQLite (`data/app.db`)
- **Testing**: pytest, pytest-asyncio, httpx
- **Formatting & Linting**: ruff
- **Packaging**: Docker, Docker Compose, Makefile, GitHub Actions CI

---

## 🚀 Quickstart (Offline / Mock Mode)

Run the entire system without external model servers or paid API keys:

```bash
# 1. Install dependencies
make install

# 2. Seed SQLite database with sample fixture orders
make seed

# 3. Run FastAPI server (defaults to LLM_PROVIDER=mock)
make run
```

Access the interactive API docs at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## 🦙 Local Qwen 2.5 Quickstart (via Ollama)

1. **Install Ollama** from [ollama.ai](https://ollama.ai).
2. **Start Ollama server**:
   ```bash
   ollama serve
   ```
3. **Pull models**:
   ```bash
   ollama pull qwen2.5:7b-instruct
   ollama pull nomic-embed-text
   ```
4. **Configure environment**:
   ```bash
   cp .env.local.qwen.example .env
   ```
5. **Verify connectivity**:
   ```bash
   python scripts/check_local_model.py
   ```
6. **Run application**:
   ```bash
   make run-local-qwen
   ```

> 💡 **Note on Model Size**: For best results with multi-step tool calling, use `qwen2.5:7b-instruct` or larger. Smaller models (1B to 3B) are less reliable for complex structured tool parsing.

---

## 🦙 Local Llama 3.1 Quickstart (via Ollama)

1. **Install Ollama** and start the server:
   ```bash
   ollama serve
   ```
2. **Pull models**:
   ```bash
   ollama pull llama3.1:8b-instruct
   ollama pull nomic-embed-text
   ```
3. **Configure environment**:
   ```bash
   cp .env.local.llama.example .env
   ```
4. **Verify connectivity**:
   ```bash
   python scripts/check_local_model.py
   ```
5. **Run application**:
   ```bash
   make run-local-llama
   ```

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `mock` | `mock`, `ollama`, or `openai_compatible` |
| `LLM_BASE_URL` | `http://localhost:11434/v1` | Base URL for LLM completions API |
| `LLM_API_KEY` | `ollama` | API key (or placeholder for local servers) |
| `LLM_MODEL` | `qwen2.5:7b-instruct` | LLM model identifier |
| `LLM_TEMPERATURE` | `0.1` | Sampling temperature |
| `LLM_TIMEOUT_SECONDS` | `60.0` | HTTP request timeout |
| `LLM_MAX_TOKENS` | `1024` | Maximum completion tokens |
| `EMBEDDING_PROVIDER` | `mock` | `mock`, `ollama`, or `openai_compatible` |
| `EMBEDDING_BASE_URL` | `http://localhost:11434/api/embeddings` | Embeddings endpoint URL |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Embedding model identifier |
| `CACHE_SIMILARITY_THRESHOLD` | `0.82` | Cosine similarity threshold for cache hits |
| `MAX_AGENT_STEPS` | `5` | Maximum tool execution loop iterations |
| `DATABASE_PATH` | `data/app.db` | Path to SQLite database file |
| `KNOWLEDGE_BASE_DIR` | `knowledge_base` | Directory containing policy markdown files |
| `TRACE_PATH` | `data/traces.jsonl` | File path for request trace storage |

---

## 📡 API Reference & curl Examples

### 1. Health Check
```bash
curl -s http://localhost:8000/health
```

### 2. Check Order Status
```bash
curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123", "message": "Where is order A1002?"}'
```

### 3. Policy Inquiry
```bash
curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123", "message": "What is your refund policy?"}'
```

### 4. Issue Refund Under $50 (Automatic Approval)
```bash
curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123", "message": "I want a refund for order A1001 for 25 dollars"}'
```

### 5. Issue Refund Over $50 (Requires Human Approval)
```bash
curl -s -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123", "message": "I want a refund for order A1002 for 120 dollars"}'
```

### 6. Retrieve Request Trace
```bash
curl -s http://localhost:8000/traces/<trace_id>
```

---

## 🧪 Testing & Evaluation

### Run Test Suite
```bash
make test
```
All unit and integration tests run offline without network access.

### Run Golden Case Evaluations
```bash
make eval
```
Evaluates 15 comprehensive golden test cases and produces:
- `reports/eval_report.json`
- `reports/eval_report.md`

---

## 📊 Observability & Tracing

Each execution generates a unique `trace_id` saved to `data/traces.jsonl` recording:
- Redacted customer input and PII status
- Input/output guardrail checks
- Semantic cache status
- Router intent classification
- Intermediate tool calls, arguments, and return values
- Token consumption and estimated dollar cost
- Exact millisecond latency

---

## 🚢 Docker & Production Deployment

```bash
# Build Docker image
make docker-build

# Run container
make docker-run
```

Or using Docker Compose:
```bash
docker compose up -d
```

---

## 🔒 Production Considerations & Limitations

1. **State Isolation**: SQLite is utilized for simple single-node local execution. For high-concurrency multi-replica cloud clusters, swap SQLite with PostgreSQL / Cloud SQL and Redis for distributed caching.
2. **Semantic Cache Invalidation**: Caches are keyed to semantic query intent. Ensure database order status mutations clear any cached order lookups for the affected customer.
3. **Model Fallback Logic**: Open-weight models occasionally emit markdown code blocks instead of native tool calls; our resilient dual-parser architecture guarantees graceful extraction.

---

## 💼 Resume Highlight

> "Built a production-grade customer resolution agent with tool calling, guardrails, semantic caching, and automated evaluations. Supported local Qwen and Llama models through Ollama, implemented PII redaction, prompt-injection defenses, SQLite-backed order tools, refund policy enforcement, and trace observability. Achieved deterministic offline testing with mock LLM providers and produced automated evaluation reports for reliability monitoring."
