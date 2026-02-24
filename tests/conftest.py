"""Shared pytest fixtures and configuration."""

from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def base_state() -> dict:
    """Minimal AgentState-compatible dict for node testing."""
    return {
        "raw_input": "I want a refund for my order.",
        "messages": [],
        "thread_id": "",
        "error": None,
    }


@pytest.fixture
def email_state() -> dict:
    """AgentState after parse_input has run on an email."""
    return {
        "raw_input": "Subject: Refund Request\nFrom: customer@example.com\n\nI want a refund.",
        "subject": "Refund Request",
        "sender": "customer@example.com",
        "body": "I want a refund.",
        "is_email": True,
        "messages": [],
        "thread_id": "",
        "error": None,
    }


@pytest.fixture
def classified_state(email_state: dict) -> dict:
    """AgentState after classify_intent has run."""
    return {
        **email_state,
        "intent": "refund",
        "confidence": 0.9,
    }


@pytest.fixture
def templated_state(classified_state: dict) -> dict:
    """AgentState after select_template has run."""
    return {
        **classified_state,
        "template": "Tone: empathetic\n\nInstructions: Acknowledge the refund request.",
    }


@pytest.fixture
def mock_graph():
    """A mock LangGraph that returns a predictable state."""
    graph = MagicMock()
    graph.ainvoke = AsyncMock(
        return_value={
            "subject": "Refund Request",
            "sender": "customer@example.com",
            "body": "I want a refund.",
            "is_email": True,
            "intent": "refund",
            "confidence": 0.9,
            "template": "...",
            "draft_response": "Dear customer, we will process your refund.",
            "final_response": "Dear customer, we will process your refund.",
            "thread_id": "thread-123",
            "messages": [],
            "error": None,
        }
    )
    return graph


@pytest.fixture
def mock_graph_error():
    """A mock LangGraph that returns an error state."""
    graph = MagicMock()
    graph.ainvoke = AsyncMock(
        return_value={
            "subject": "",
            "sender": "",
            "body": "",
            "is_email": False,
            "intent": "general",
            "confidence": 0.5,
            "template": "",
            "draft_response": "",
            "final_response": "",
            "thread_id": None,
            "messages": [],
            "error": "LLM generation failed: API quota exceeded",
        }
    )
    return graph


@pytest.fixture
def test_client(mock_graph) -> Generator[TestClient, None, None]:
    """FastAPI TestClient with a mocked graph."""
    # Patch build_graph so the app uses our mock during startup
    with patch("app.main.build_graph", return_value=mock_graph):
        # Patch get_settings to avoid needing a real .env in tests
        with patch("app.config.get_settings") as mock_settings:
            settings = MagicMock()
            settings.app_env = "development"
            settings.log_level = "ERROR"
            settings.gemini_model = "gemini-2.0-flash"
            settings.is_production = False
            settings.enable_metrics = False
            mock_settings.return_value = settings

            from app.main import create_app
            app = create_app()
            with TestClient(app) as client:
                # Manually attach the service since lifespan may not run in sync TestClient
                from app.services.email_service import EmailService
                app.state.email_service = EmailService(graph=mock_graph)
                yield client
