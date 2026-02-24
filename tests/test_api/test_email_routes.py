"""API route tests using FastAPI TestClient."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.models.request import EmailRequest
from app.models.response import EmailResponse
from app.services.email_service import EmailService


def _make_client(mock_response: EmailResponse | None = None, raise_error: bool = False):
    """Factory to create a TestClient with a fully mocked EmailService."""
    mock_service = MagicMock(spec=EmailService)

    if raise_error:
        mock_service.generate = AsyncMock(side_effect=RuntimeError("LLM generation failed"))
    else:
        mock_service.generate = AsyncMock(
            return_value=mock_response
            or EmailResponse(
                subject="Refund Request",
                sender="customer@example.com",
                intent="refund",
                confidence=0.9,
                response="Dear customer, we will process your refund.",
                thread_id=None,
                is_email=True,
            )
        )

    with patch("app.main.build_graph", return_value=MagicMock()), \
         patch("app.config.get_settings") as mock_settings, \
         patch("app.utils.logging.configure_logging"):

        settings = MagicMock()
        settings.app_env = "development"
        settings.log_level = "ERROR"
        settings.is_production = False
        settings.enable_metrics = False
        mock_settings.return_value = settings

        from app.main import create_app
        app = create_app()
        app.state.email_service = mock_service

        return TestClient(app)


class TestEmailEndpointSuccess:
    def test_returns_200_for_valid_email(self):
        client = _make_client()
        response = client.post("/email/", json={
            "raw_input": "Subject: Refund\nFrom: a@b.com\n\nI want a refund.",
        })

        assert response.status_code == 200

    def test_response_contains_required_fields(self):
        client = _make_client()
        response = client.post("/email/", json={
            "raw_input": "Subject: Refund\nFrom: a@b.com\n\nI want a refund.",
        })
        data = response.json()

        assert "subject" in data
        assert "intent" in data
        assert "confidence" in data
        assert "response" in data
        assert "is_email" in data

    def test_thread_id_passed_through(self):
        custom_response = EmailResponse(
            subject="Test",
            sender="",
            intent="general",
            confidence=0.5,
            response="Thank you.",
            thread_id="my-thread",
            is_email=False,
        )
        client = _make_client(mock_response=custom_response)
        response = client.post("/email/", json={
            "raw_input": "Hello, I need help.",
            "thread_id": "my-thread",
        })

        assert response.json()["thread_id"] == "my-thread"

    def test_request_id_header_present(self):
        client = _make_client()
        response = client.post("/email/", json={"raw_input": "Help me please."})

        assert "x-request-id" in response.headers


class TestEmailEndpointValidation:
    def test_missing_raw_input_returns_422(self):
        client = _make_client()
        response = client.post("/email/", json={})

        assert response.status_code == 422

    def test_too_short_raw_input_returns_422(self):
        client = _make_client()
        response = client.post("/email/", json={"raw_input": "Hi"})

        assert response.status_code == 422

    def test_empty_raw_input_returns_422(self):
        client = _make_client()
        response = client.post("/email/", json={"raw_input": "   "})

        assert response.status_code == 422


class TestEmailEndpointErrors:
    def test_llm_failure_returns_500(self):
        client = _make_client(raise_error=True)
        response = client.post("/email/", json={
            "raw_input": "I need a refund please help me.",
        })

        assert response.status_code == 500
        data = response.json()
        assert data["detail"]["code"] == "GENERATION_FAILED"


class TestHealthEndpoint:
    def test_health_returns_200(self):
        client = _make_client()
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "ok"
