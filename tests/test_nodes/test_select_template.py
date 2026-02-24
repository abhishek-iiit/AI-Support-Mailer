"""Unit tests for the select_template node."""

import pytest

from app.graph.nodes.select_template import select_template
from app.templates.email_templates import registry


@pytest.mark.parametrize("intent", registry.list_intents())
def test_all_registered_intents_produce_template(intent: str):
    state = {"intent": intent, "messages": []}
    result = select_template(state)

    assert "template" in result
    assert len(result["template"]) > 0


def test_template_contains_tone_and_instructions():
    state = {"intent": "refund", "messages": []}
    result = select_template(state)

    template = result["template"]
    assert "Tone:" in template
    assert "Instructions:" in template
    assert "Opening line:" in template
    assert "Closing line:" in template


def test_unknown_intent_falls_back_to_general():
    state = {"intent": "totally_unknown_intent", "messages": []}
    result = select_template(state)

    # Should not raise; fallback to general template
    assert len(result["template"]) > 0


def test_missing_intent_falls_back_gracefully():
    state = {"messages": []}  # no intent key
    result = select_template(state)

    assert "template" in result
    assert len(result["template"]) > 0


def test_state_preserved():
    state = {"intent": "billing", "thread_id": "t-1", "confidence": 0.8, "messages": []}
    result = select_template(state)

    assert result["thread_id"] == "t-1"
    assert result["confidence"] == 0.8
