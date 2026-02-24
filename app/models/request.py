"""API request models."""

from pydantic import BaseModel, Field, field_validator


class EmailRequest(BaseModel):
    """Incoming request payload for the email generation endpoint."""

    raw_input: str = Field(
        ...,
        min_length=10,
        max_length=10_000,
        description=(
            "The customer's email or plain-text message. "
            "May include email headers (Subject:, From:) or be a bare message."
        ),
        examples=[
            "Subject: Refund Request\nFrom: john@example.com\n\nI would like a refund for order #1234.",
            "My package hasn't arrived yet. It was supposed to come last Tuesday.",
        ],
    )
    thread_id: str | None = Field(
        default=None,
        max_length=128,
        description="Optional conversation thread ID for multi-turn support.",
    )

    @field_validator("raw_input")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("raw_input must not be blank")
        return stripped
