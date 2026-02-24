"""Unit tests for the parse_input node."""

import pytest

from app.graph.nodes.parse_input import parse_input


class TestParseInputEmailFormat:
    def test_detects_email_with_subject_and_from(self):
        state = {"raw_input": "Subject: Order Issue\nFrom: alice@example.com\n\nMy order is wrong."}
        result = parse_input(state)

        assert result["is_email"] is True
        assert result["subject"] == "Order Issue"
        assert result["sender"] == "alice@example.com"
        assert "My order is wrong." in result["body"]

    def test_detects_email_with_subject_only(self):
        state = {"raw_input": "Subject: Test\n\nSome message here."}
        result = parse_input(state)

        assert result["is_email"] is True
        assert result["subject"] == "Test"
        assert result["sender"] == ""

    def test_strips_header_lines_from_body(self):
        state = {
            "raw_input": "Subject: Billing\nFrom: bob@example.com\nTo: support@company.com\n\nI have a billing question."
        }
        result = parse_input(state)

        assert "Subject:" not in result["body"]
        assert "From:" not in result["body"]
        assert "I have a billing question." in result["body"]

    def test_case_insensitive_header_detection(self):
        state = {"raw_input": "SUBJECT: Test\nFROM: user@test.com\n\nMessage body."}
        result = parse_input(state)

        assert result["is_email"] is True


class TestParseInputPlainMessage:
    def test_plain_message_not_detected_as_email(self):
        state = {"raw_input": "I haven't received my package yet. Please help."}
        result = parse_input(state)

        assert result["is_email"] is False
        assert result["sender"] == ""

    def test_plain_message_body_unchanged(self):
        raw = "I haven't received my package yet. Please help."
        state = {"raw_input": raw}
        result = parse_input(state)

        assert result["body"] == raw

    def test_plain_message_subject_derived_from_first_sentence(self):
        state = {"raw_input": "I want a refund for my order. It was defective."}
        result = parse_input(state)

        assert "I want a refund" in result["subject"]

    def test_long_first_sentence_is_truncated(self):
        long_msg = "A" * 100 + ". Rest of message."
        state = {"raw_input": long_msg}
        result = parse_input(state)

        assert len(result["subject"]) <= 63  # 60 chars + ellipsis

    def test_error_cleared_on_success(self):
        state = {"raw_input": "Simple message.", "error": "previous error"}
        result = parse_input(state)

        assert result["error"] is None

    def test_existing_state_preserved(self):
        state = {"raw_input": "Hello.", "thread_id": "thread-42", "messages": []}
        result = parse_input(state)

        assert result["thread_id"] == "thread-42"
