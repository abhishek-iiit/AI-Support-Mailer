"""Unit tests for the classify_intent node."""

import pytest

from app.graph.nodes.classify_intent import classify_intent


@pytest.mark.parametrize(
    "body, expected_intent",
    [
        ("I want a refund for my purchase", "refund"),
        ("Please give me my money back", "refund"),
        ("My package hasn't arrived yet", "delivery_delay"),
        ("Where is my order? It is delayed", "delivery_delay"),
        ("The app keeps crashing on startup", "technical_support"),
        ("There is an error when I log in", "technical_support"),
        ("I was overcharged on my invoice", "billing"),
        ("I need to cancel my subscription", "cancellation"),
        ("I forgot my password and can't log in", "account_access"),
        ("I just have a general inquiry", "general"),
    ],
)
def test_intent_classification(body: str, expected_intent: str):
    state = {"body": body, "subject": "", "messages": []}
    result = classify_intent(state)

    assert result["intent"] == expected_intent


def test_confidence_is_between_0_and_1():
    state = {"body": "I want a refund", "subject": "", "messages": []}
    result = classify_intent(state)

    assert 0.0 <= result["confidence"] <= 1.0


def test_subject_included_in_classification():
    # Subject says refund but body is neutral
    state = {"body": "Please help me.", "subject": "Refund Request", "messages": []}
    result = classify_intent(state)

    assert result["intent"] == "refund"


def test_unknown_message_falls_back_to_general():
    state = {"body": "Hello, I have a question about the weather.", "subject": "", "messages": []}
    result = classify_intent(state)

    assert result["intent"] == "general"
    assert result["confidence"] == 0.5


def test_state_fields_preserved():
    state = {
        "body": "refund please",
        "subject": "Refund",
        "thread_id": "t-999",
        "messages": [],
        "is_email": True,
    }
    result = classify_intent(state)

    assert result["thread_id"] == "t-999"
    assert result["is_email"] is True
