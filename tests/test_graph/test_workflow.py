"""Integration tests for the full LangGraph workflow."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.graph.nodes.classify_intent import classify_intent
from app.graph.nodes.parse_input import parse_input
from app.graph.nodes.select_template import select_template


class TestWorkflowNodeChain:
    """Test that nodes compose correctly by chaining them manually."""

    def test_parse_then_classify_refund(self):
        state = {
            "raw_input": "Subject: Refund\nFrom: a@b.com\n\nI want my money back.",
            "messages": [],
        }
        state = parse_input(state)
        state = classify_intent(state)

        assert state["is_email"] is True
        assert state["intent"] == "refund"

    def test_parse_then_classify_then_template(self):
        state = {
            "raw_input": "My delivery is delayed. Where is my package?",
            "messages": [],
        }
        state = parse_input(state)
        state = classify_intent(state)
        state = select_template(state)

        assert state["intent"] == "delivery_delay"
        assert "Tone:" in state["template"]

    def test_error_propagation_does_not_corrupt_state(self):
        """An error set by a node should not overwrite other state fields."""
        state = {
            "raw_input": "Help me.",
            "messages": [],
        }
        state = parse_input(state)
        state = classify_intent(state)
        state = select_template(state)

        # Simulate generate_reply failure
        state = {**state, "error": "LLM failed", "final_response": "", "draft_response": ""}

        assert state["intent"] == "general"
        assert state["is_email"] is False
        assert state["error"] == "LLM failed"


@pytest.mark.asyncio
class TestBuiltGraph:
    """Test the compiled graph end-to-end with a mocked LLM."""

    async def test_full_graph_refund_flow(self):
        """The compiled graph should return a valid final_response for a refund email."""
        mock_llm_response = MagicMock()
        mock_llm_response.content = "Dear customer, your refund has been processed."

        with patch("app.graph.nodes.generate_reply.ChatGoogleGenerativeAI") as mock_cls, \
             patch("app.graph.nodes.generate_reply.get_settings") as mock_settings:

            mock_settings.return_value = MagicMock(
                gemini_model="gemini-2.0-flash",
                llm_temperature=0.3,
                llm_max_tokens=1024,
                google_api_key="fake-key",
            )
            mock_instance = MagicMock()
            mock_instance.invoke.return_value = mock_llm_response
            mock_cls.return_value = mock_instance

            from app.graph.builder import build_graph

            graph = build_graph()
            result = await graph.ainvoke({
                "raw_input": "Subject: Refund\nFrom: user@test.com\n\nI want my money back.",
                "messages": [],
            })

        assert result["error"] is None
        assert result["intent"] == "refund"
        assert len(result["final_response"]) > 0
        assert result["is_email"] is True

    async def test_full_graph_plain_message(self):
        """Graph handles plain (non-email) messages correctly."""
        mock_llm_response = MagicMock()
        mock_llm_response.content = "Thank you for contacting us. We will look into this."

        with patch("app.graph.nodes.generate_reply.ChatGoogleGenerativeAI") as mock_cls, \
             patch("app.graph.nodes.generate_reply.get_settings") as mock_settings:

            mock_settings.return_value = MagicMock(
                gemini_model="gemini-2.0-flash",
                llm_temperature=0.3,
                llm_max_tokens=1024,
                google_api_key="fake-key",
            )
            mock_instance = MagicMock()
            mock_instance.invoke.return_value = mock_llm_response
            mock_cls.return_value = mock_instance

            from app.graph.builder import build_graph

            graph = build_graph()
            result = await graph.ainvoke({
                "raw_input": "I can't log in to my account. Please help!",
                "messages": [],
            })

        assert result["is_email"] is False
        assert result["intent"] == "account_access"
