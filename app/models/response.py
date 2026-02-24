"""API response models."""

from pydantic import BaseModel, Field


class EmailResponse(BaseModel):
    """Successful email generation response."""

    subject: str = Field(description="Parsed or inferred email subject.")
    sender: str = Field(description="Parsed sender address (empty for plain messages).")
    intent: str = Field(description="Classified intent category.")
    confidence: float = Field(description="Classification confidence (0.0–1.0).")
    response: str = Field(description="Generated customer support email body.")
    thread_id: str | None = Field(default=None, description="Conversation thread ID if provided.")
    is_email: bool = Field(description="True if the input was structured as an email.")


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    """Standard error envelope."""

    status: str = "error"
    error: ErrorDetail
