"""LangGraph agent state definition.

All nodes read from and write to this shared state object.
Each field is optional so nodes can be composed independently.
"""

from typing import Annotated

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class AgentState(TypedDict, total=False):
    """Shared state passed between all graph nodes.

    Fields
    ------
    raw_input:
        The original text received from the customer (email or plain message).
    subject:
        Parsed email subject, or auto-generated label for plain messages.
    sender:
        Parsed sender email address (empty string if not an email).
    body:
        Cleaned message body text used for classification and generation.
    is_email:
        True if the raw_input contained email headers (Subject/From).
    intent:
        Classified intent category (e.g. "refund", "delivery_delay").
    confidence:
        Confidence score (0.0–1.0) of the intent classification.
    template:
        The selected response template text.
    draft_response:
        Raw LLM output before any post-processing.
    final_response:
        Cleaned, validated final email response ready to be sent.
    thread_id:
        Optional conversation thread identifier for multi-turn support.
    messages:
        LangGraph message history (append-only via add_messages reducer).
    error:
        Error message if any node failed; None on success.
    """

    raw_input: str
    subject: str
    sender: str
    body: str
    is_email: bool
    intent: str
    confidence: float
    template: str
    draft_response: str
    final_response: str
    thread_id: str
    messages: Annotated[list, add_messages]
    error: str | None
