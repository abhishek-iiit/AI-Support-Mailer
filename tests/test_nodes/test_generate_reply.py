"""Unit tests for the generate_reply node (LLM mocked)."""

from unittest.mock import MagicMock, patch

import pytest

from app.graph.nodes.generate_reply import _clean_response, _build_user_prompt


class TestCleanResponse:
    def test_strips_subject_header(self):
        text = "Subject: Re: Refund\n\nDear customer, your refund is approved."
        result = _clean_response(text)

        assert "Subject:" not in result
        assert "Dear customer" in result

    def test_strips_from_header(self):
        text = "From: support@company.com\n\nWe received your request."
        result = _clean_response(text)

        assert "From:" not in result

    def test_strips_markdown_bold(self):
        text = "**Important**: We will process your refund."
        result = _clean_response(text)

        assert "**" not in result
        assert "Important" in result

    def test_strips_markdown_italic(self):
        text = "*Note*: Please allow 3-5 business days."
        result = _clean_response(text)

        assert "*Note*" not in result

    def test_clean_text_unchanged(self):
        text = "Dear customer, thank you for contacting us."
        result = _clean_response(text)

        assert result == text


class TestBuildUserPrompt:
    def test_includes_subject(self):
        state = {
            "subject": "Refund Request",
            "body": "I want my money back.",
            "template": "Tone: empathetic",
        }
        prompt = _build_user_prompt(state)

        assert "Refund Request" in prompt

    def test_includes_body(self):
        state = {
            "subject": "Test",
            "body": "I want my money back.",
            "template": "Tone: empathetic",
        }
        prompt = _build_user_prompt(state)

        assert "I want my money back." in prompt

    def test_includes_template(self):
        state = {
            "subject": "Test",
            "body": "body text",
            "template": "Tone: professional",
        }
        prompt = _build_user_prompt(state)

        assert "Tone: professional" in prompt


class TestGenerateReplyNode:
    def test_success_path(self):
        """LLM returns a valid response."""
        from app.graph.nodes.generate_reply import generate_reply

        mock_response = MagicMock()
        mock_response.content = "Dear customer, we will process your refund within 3-5 business days."

        with patch("app.graph.nodes.generate_reply.ChatGoogleGenerativeAI") as mock_llm_class, \
             patch("app.graph.nodes.generate_reply.get_settings") as mock_settings:

            mock_settings.return_value = MagicMock(
                gemini_model="gemini-2.0-flash",
                llm_temperature=0.3,
                llm_max_tokens=1024,
                google_api_key="fake-key",
            )
            mock_llm_instance = MagicMock()
            mock_llm_instance.invoke.return_value = mock_response
            mock_llm_class.return_value = mock_llm_instance

            state = {
                "subject": "Refund",
                "body": "I want a refund.",
                "template": "Tone: empathetic",
                "messages": [],
            }
            result = generate_reply(state)

        assert result["error"] is None
        assert "refund" in result["final_response"].lower()
        assert result["draft_response"] == mock_response.content

    def test_llm_exception_sets_error(self):
        """LLM raises an exception — error is captured, not re-raised."""
        from app.graph.nodes.generate_reply import generate_reply

        with patch("app.graph.nodes.generate_reply.ChatGoogleGenerativeAI") as mock_llm_class, \
             patch("app.graph.nodes.generate_reply.get_settings") as mock_settings:

            mock_settings.return_value = MagicMock(
                gemini_model="gemini-2.0-flash",
                llm_temperature=0.3,
                llm_max_tokens=1024,
                google_api_key="fake-key",
            )
            mock_llm_instance = MagicMock()
            mock_llm_instance.invoke.side_effect = Exception("API quota exceeded")
            mock_llm_class.return_value = mock_llm_instance

            state = {
                "subject": "Test",
                "body": "Help me.",
                "template": "...",
                "messages": [],
            }
            result = generate_reply(state)

        assert result["error"] is not None
        assert "API quota exceeded" in result["error"]
        assert result["final_response"] == ""
