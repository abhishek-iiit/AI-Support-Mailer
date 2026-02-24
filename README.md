# AI Support Mailer

A production-grade AI-powered customer support email generator built with **LangGraph**, **LangChain**, **Google Gemini**, and **FastAPI**.

The system takes a raw customer email or plain-text message, classifies the intent, selects the appropriate response template, and generates a professional reply — all in a single API call.

---

## Architecture

```
Customer Message
      │
      ▼
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ parse_input │────▶│ classify_intent  │────▶│ select_template │────▶│ generate_reply  │
│             │     │                  │     │                 │     │   (Gemini LLM)  │
│ Detects if  │     │ Keyword scoring  │     │ Maps intent to  │     │ Synthesises a   │
│ input is an │     │ across 6 intents │     │ tone + template │     │ professional    │
│ email or    │     │ + fallback to    │     │ instructions    │     │ email response  │
│ plain msg   │     │ "general"        │     │                 │     │                 │
└─────────────┘     └──────────────────┘     └─────────────────┘     └─────────────────┘
                                                                               │
                                                                               ▼
                                                                      JSON API Response
```

### Recognised Intent Categories

| Intent | Example triggers |
|---|---|
| `refund` | "I want a refund", "money back", "chargeback" |
| `delivery_delay` | "where is my order", "package delayed", "tracking" |
| `technical_support` | "app crashing", "error", "not working" |
| `billing` | "invoice", "overcharged", "payment failed" |
| `cancellation` | "cancel subscription", "close account", "unsubscribe" |
| `account_access` | "forgot password", "locked out", "can't log in" |
| `general` | anything else (fallback) |

---

## Project Structure

```
AI-Support-Mailer/
├── app/
│   ├── main.py                     # FastAPI app factory + lifespan
│   ├── config.py                   # Settings via pydantic-settings
│   ├── graph/
│   │   ├── state.py                # AgentState TypedDict
│   │   ├── builder.py              # StateGraph assembly
│   │   └── nodes/
│   │       ├── parse_input.py      # Node 1: detect email vs plain msg
│   │       ├── classify_intent.py  # Node 2: keyword-based classification
│   │       ├── select_template.py  # Node 3: template lookup
│   │       └── generate_reply.py   # Node 4: Gemini LLM invocation
│   ├── templates/
│   │   └── email_templates.py      # Template registry (7 intents)
│   ├── models/
│   │   ├── request.py              # EmailRequest Pydantic model
│   │   └── response.py             # EmailResponse Pydantic model
│   ├── services/
│   │   └── email_service.py        # Orchestrates graph invocation
│   ├── api/
│   │   ├── routes/
│   │   │   ├── email.py            # POST /email/
│   │   │   └── health.py           # GET /health
│   │   └── middleware/
│   │       └── logging.py          # Request logging + Prometheus metrics
│   └── utils/
│       ├── metrics.py              # Prometheus counters + histograms
│       └── logging.py              # structlog configuration
├── tests/
│   ├── conftest.py                 # Shared fixtures
│   ├── test_nodes/                 # Unit tests for each graph node
│   ├── test_graph/                 # Integration tests (full workflow)
│   └── test_api/                   # Route tests (TestClient)
├── docker/
│   └── prometheus.yml              # Prometheus scrape config
├── .github/
│   └── workflows/
│       └── ci.yml                  # Lint + typecheck + test + Docker CI
├── Dockerfile                      # Multi-stage production image
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- A [Google AI Studio](https://aistudio.google.com/apikey) API key

### 1. Clone and set up environment

```bash
git clone <repo-url>
cd AI-Support-Mailer

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your API key:

```env
GOOGLE_API_KEY=your-google-api-key-here
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now available at `http://localhost:8000`.

- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`
- Prometheus metrics: `http://localhost:8000/metrics`

---

## API Reference

### `POST /email/`

Generate a customer support email response.

**Request**

```json
{
  "raw_input": "Subject: Refund Request\nFrom: customer@example.com\n\nI would like a refund for order #1234. The item was damaged.",
  "thread_id": "optional-conversation-id"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `raw_input` | string | Yes | Raw customer email or plain message (10–10,000 chars) |
| `thread_id` | string | No | Conversation thread ID for multi-turn tracking |

**Response `200 OK`**

```json
{
  "subject": "Refund Request",
  "sender": "customer@example.com",
  "intent": "refund",
  "confidence": 0.83,
  "response": "Thank you for reaching out to us regarding your refund request...",
  "thread_id": null,
  "is_email": true
}
```

**Error `500`**

```json
{
  "status": "error",
  "error": {
    "code": "GENERATION_FAILED",
    "message": "LLM generation failed: ..."
  }
}
```

### `GET /health`

```json
{ "status": "ok", "version": "0.1.0" }
```

### `GET /metrics`

Prometheus metrics endpoint. Exposes:

| Metric | Type | Description |
|---|---|---|
| `http_requests_total` | Counter | Requests by method, endpoint, status code |
| `http_request_duration_seconds` | Histogram | Request latency |
| `email_generations_total` | Counter | Generations by intent and status |
| `email_generation_duration_seconds` | Histogram | End-to-end generation time |
| `llm_errors_total` | Counter | LLM invocation failures |

---

## Running Tests

```bash
# Run all tests with coverage report
GOOGLE_API_KEY=fake-key .venv/bin/pytest

# Run a specific test module
GOOGLE_API_KEY=fake-key .venv/bin/pytest tests/test_nodes/ -v

# Run without coverage (faster)
GOOGLE_API_KEY=fake-key .venv/bin/pytest --no-cov
```

> All LLM calls are mocked — no real API key is needed for tests.

**Current coverage: 92%** across all modules.

```
app/api/middleware/logging.py      100%
app/api/routes/email.py            100%
app/api/routes/health.py           100%
app/config.py                      100%
app/graph/builder.py               100%
app/graph/nodes/classify_intent.py 100%
app/graph/nodes/generate_reply.py  100%
app/graph/nodes/parse_input.py     100%
app/graph/nodes/select_template.py 100%
app/templates/email_templates.py   100%
app/utils/metrics.py               100%
```

---

## Docker

### Run with Docker Compose

```bash
# Copy and configure environment
cp .env.example .env
# Set GOOGLE_API_KEY in .env

# Start the API
docker-compose up --build

# Start with Prometheus monitoring
docker-compose --profile monitoring up --build
```

### Build and run manually

```bash
docker build -t ai-support-mailer .
docker run -p 8000:8000 --env-file .env ai-support-mailer
```

---

## Configuration Reference

All settings are loaded from environment variables or a `.env` file.

| Variable | Default | Description |
|---|---|---|
| `GOOGLE_API_KEY` | — | **Required.** Google AI API key |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model name |
| `LLM_TEMPERATURE` | `0.3` | LLM sampling temperature (0.0–1.0) |
| `LLM_MAX_TOKENS` | `1024` | Max output tokens per generation |
| `APP_ENV` | `development` | `development`, `staging`, or `production` |
| `APP_HOST` | `0.0.0.0` | Bind host |
| `APP_PORT` | `8000` | Bind port |
| `LOG_LEVEL` | `INFO` | Logging level |
| `ENABLE_METRICS` | `true` | Enable Prometheus `/metrics` endpoint |

> In `production` mode, Swagger UI (`/docs`) and ReDoc (`/redoc`) are disabled.

---

## CI/CD

GitHub Actions runs on every push and pull request:

| Job | Tool | What it checks |
|---|---|---|
| **Lint** | `ruff` | Code style and formatting |
| **Type check** | `mypy` | Static type correctness |
| **Tests** | `pytest` | All 59 unit + integration tests |
| **Docker** | `docker buildx` | Image builds successfully |

Coverage reports are uploaded to [Codecov](https://codecov.io) automatically.

---

## Extending the System

### Add a new intent

1. Add keyword patterns to `_INTENT_KEYWORDS` in `app/graph/nodes/classify_intent.py`
2. Register a template in `app/templates/email_templates.py`
3. Add test cases to `tests/test_nodes/test_classify_intent.py`

### Swap the LLM

Replace `ChatGoogleGenerativeAI` in `app/graph/nodes/generate_reply.py` with any LangChain-compatible chat model (`ChatOpenAI`, `ChatAnthropic`, etc.) and update `app/config.py` accordingly.

### Add conversation memory

Pass a `MemorySaver` checkpointer to `graph.compile()` in `app/graph/builder.py` and provide a `thread_id` in every request.

---

## License

MIT
