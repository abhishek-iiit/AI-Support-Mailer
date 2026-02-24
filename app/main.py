"""FastAPI application factory and lifespan management."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.api.middleware.logging import RequestLoggingMiddleware
from app.api.routes.email import router as email_router
from app.api.routes.health import router as health_router
from app.config import get_settings
from app.graph.builder import build_graph
from app.services.email_service import EmailService
from app.utils.logging import configure_logging

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup and shutdown lifecycle.

    On startup:
      - Configure structured logging
      - Compile the LangGraph workflow
      - Attach EmailService to app.state

    On shutdown:
      - Log clean exit
    """
    settings = get_settings()
    configure_logging(settings.log_level)

    logger.info("app.starting", env=settings.app_env, model=settings.gemini_model)

    graph = build_graph()
    app.state.email_service = EmailService(graph=graph)

    logger.info("app.ready")
    yield
    logger.info("app.shutdown")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="AI Support Mailer",
        description=(
            "Production-grade customer support email generator powered by "
            "LangChain, LangGraph, and Google Gemini."
        ),
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ---------------------------------------------------------------------------
    # Middleware (order matters — outermost added last)
    # ---------------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if not settings.is_production else [],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)

    # ---------------------------------------------------------------------------
    # Routes
    # ---------------------------------------------------------------------------
    app.include_router(health_router)
    app.include_router(email_router)

    # ---------------------------------------------------------------------------
    # Prometheus metrics endpoint
    # ---------------------------------------------------------------------------
    if settings.enable_metrics:
        metrics_app = make_asgi_app()
        app.mount("/metrics", metrics_app)

    return app


# Module-level app instance (used by uvicorn / gunicorn)
app = create_app()
