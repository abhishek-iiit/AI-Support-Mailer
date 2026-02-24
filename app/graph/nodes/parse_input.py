"""Node 1: Parse Input.

Detects whether the incoming text is a structured email (has Subject/From
headers) or a plain message, then extracts subject, sender, and body.
"""

import re

from app.graph.state import AgentState

# Regex to detect email-style headers (case-insensitive)
_SUBJECT_RE = re.compile(r"^subject\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
_FROM_RE = re.compile(r"^from\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
_HEADER_BLOCK_RE = re.compile(
    r"^(subject|from|to|date|cc|bcc)\s*:.*$",
    re.IGNORECASE | re.MULTILINE,
)


def parse_input(state: AgentState) -> AgentState:
    """Parse raw_input into structured fields.

    Sets: subject, sender, body, is_email.
    """
    raw = (state.get("raw_input") or "").strip()

    subject_match = _SUBJECT_RE.search(raw)
    from_match = _FROM_RE.search(raw)

    is_email = bool(subject_match or from_match)

    if is_email:
        subject = subject_match.group(1).strip() if subject_match else "No Subject"
        sender = from_match.group(1).strip() if from_match else ""

        # Remove header lines to get clean body
        body = _HEADER_BLOCK_RE.sub("", raw).strip()
    else:
        # Plain message — derive a synthetic subject from first sentence
        first_sentence = raw.split(".")[0].strip()
        subject = (first_sentence[:60] + "…") if len(first_sentence) > 60 else first_sentence
        sender = ""
        body = raw

    return {
        **state,
        "subject": subject,
        "sender": sender,
        "body": body,
        "is_email": is_email,
        "error": None,
    }
