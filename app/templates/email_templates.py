"""Email response template registry.

Each intent category maps to a template that guides the LLM toward
the correct tone, structure, and content for a professional reply.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class EmailTemplate:
    """Immutable template entry."""

    intent: str
    tone: str
    instructions: str
    opening: str
    closing: str


# ---------------------------------------------------------------------------
# Template definitions
# ---------------------------------------------------------------------------

_TEMPLATES: dict[str, EmailTemplate] = {
    "refund": EmailTemplate(
        intent="refund",
        tone="empathetic and solution-focused",
        instructions=(
            "Acknowledge the customer's frustration. "
            "Confirm the refund request has been received and explain the next steps clearly. "
            "Provide a realistic timeline (3–5 business days for most payment methods). "
            "Offer a direct escalation path if needed."
        ),
        opening="Thank you for reaching out to us regarding your refund request.",
        closing=(
            "We appreciate your patience and will ensure this is resolved promptly. "
            "Please don't hesitate to contact us if you need further assistance."
        ),
    ),
    "delivery_delay": EmailTemplate(
        intent="delivery_delay",
        tone="reassuring and transparent",
        instructions=(
            "Apologise for the inconvenience. "
            "Provide an updated estimated delivery window if available. "
            "Explain the reason (carrier delay, high demand, etc.) without over-promising. "
            "Offer a tracking link or next steps to monitor the shipment."
        ),
        opening="Thank you for contacting us about your delivery.",
        closing=(
            "We sincerely apologise for any inconvenience this delay may have caused "
            "and appreciate your understanding."
        ),
    ),
    "technical_support": EmailTemplate(
        intent="technical_support",
        tone="professional and step-by-step",
        instructions=(
            "Acknowledge the technical issue. "
            "Provide clear, numbered troubleshooting steps. "
            "Ask for any additional diagnostic information if needed. "
            "Offer to escalate to a specialist if the issue persists."
        ),
        opening="Thank you for reaching out to our technical support team.",
        closing=(
            "Please follow the steps above and let us know if the issue persists. "
            "Our team is here to help."
        ),
    ),
    "billing": EmailTemplate(
        intent="billing",
        tone="precise and reassuring",
        instructions=(
            "Acknowledge the billing concern. "
            "Clarify any charges if information is available, or explain how to look them up. "
            "Provide the exact dispute or resolution process. "
            "Assure the customer that incorrect charges will be corrected."
        ),
        opening="Thank you for contacting us about your billing inquiry.",
        closing=(
            "We take billing accuracy very seriously and will resolve this as quickly as possible. "
            "Thank you for bringing this to our attention."
        ),
    ),
    "cancellation": EmailTemplate(
        intent="cancellation",
        tone="understanding and retention-focused",
        instructions=(
            "Acknowledge the cancellation request respectfully. "
            "Confirm what will be cancelled and the effective date. "
            "Briefly mention any retention offer (discount, pause, downgrade) without being pushy. "
            "Confirm any refund or final billing if applicable."
        ),
        opening="Thank you for contacting us regarding your cancellation request.",
        closing=(
            "We're sorry to see you go and hope to serve you again in the future. "
            "Please let us know if there is anything we can do to improve your experience."
        ),
    ),
    "account_access": EmailTemplate(
        intent="account_access",
        tone="secure and helpful",
        instructions=(
            "Acknowledge the access issue. "
            "Provide the standard account recovery steps (password reset, 2FA bypass). "
            "Remind the customer never to share credentials. "
            "Offer to manually verify identity if automated recovery fails."
        ),
        opening="Thank you for reaching out about your account access issue.",
        closing=(
            "Your account security is our top priority. "
            "Please let us know if you need further assistance accessing your account."
        ),
    ),
    "general": EmailTemplate(
        intent="general",
        tone="friendly and professional",
        instructions=(
            "Address the customer's query directly and helpfully. "
            "Keep the response concise and on-point. "
            "Offer additional resources or follow-up options."
        ),
        opening="Thank you for contacting our customer support team.",
        closing=(
            "Please don't hesitate to reach out if you have any further questions. "
            "We're always happy to help."
        ),
    ),
}

# Fallback for unknown intents
_DEFAULT_INTENT = "general"


class TemplateRegistry:
    """Lookup service for email response templates."""

    def get(self, intent: str) -> EmailTemplate:
        """Return the template for the given intent, falling back to 'general'."""
        return _TEMPLATES.get(intent, _TEMPLATES[_DEFAULT_INTENT])

    def list_intents(self) -> list[str]:
        """Return all registered intent keys."""
        return list(_TEMPLATES.keys())


# Module-level singleton
registry = TemplateRegistry()
