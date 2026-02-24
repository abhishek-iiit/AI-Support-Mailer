"""Prometheus metrics for the AI Support Mailer.

Exposes request counts, latency histograms, and per-intent counters.
All metrics are registered at import time and collected by the
/metrics endpoint via prometheus_client.
"""

from prometheus_client import Counter, Histogram, Info

# ---------------------------------------------------------------------------
# Application info
# ---------------------------------------------------------------------------
APP_INFO = Info("ai_support_mailer", "AI Support Mailer application metadata")
APP_INFO.info({"version": "0.1.0", "framework": "fastapi"})

# ---------------------------------------------------------------------------
# HTTP request metrics
# ---------------------------------------------------------------------------
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

# ---------------------------------------------------------------------------
# Email generation metrics
# ---------------------------------------------------------------------------
EMAIL_GENERATIONS_TOTAL = Counter(
    "email_generations_total",
    "Total number of email generation requests",
    ["intent", "status"],  # status: success | error
)

EMAIL_GENERATION_DURATION_SECONDS = Histogram(
    "email_generation_duration_seconds",
    "End-to-end email generation duration in seconds",
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0],
)

LLM_ERRORS_TOTAL = Counter(
    "llm_errors_total",
    "Total number of LLM invocation errors",
)
