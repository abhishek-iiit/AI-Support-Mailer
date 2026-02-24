"""Node 2: Classify Intent.

Uses keyword matching to categorise the customer message into a known
intent. Keyword-based classification is fast, cost-free, and fully
testable. For higher accuracy in production, replace or augment with
an LLM-based zero-shot classifier.
"""

import re

from app.graph.state import AgentState

# ---------------------------------------------------------------------------
# Intent keyword map — order matters (first match wins)
# ---------------------------------------------------------------------------

_INTENT_KEYWORDS: list[tuple[str, list[str]]] = [
    (
        "refund",
        [
            r"\brefund\b",
            r"\bmoney back\b",
            r"\bchargeback\b",
            r"\bget.*money.*back\b",
            r"\brefunded\b",
        ],
    ),
    (
        "delivery_delay",
        [
            r"\bdelivery\b",
            r"\bshipping\b",
            r"\bpackage\b",
            r"\bparcel\b",
            r"\btracking\b",
            r"\blate\b",
            r"\bdelayed?\b",
            r"\bnot arrived?\b",
            r"\bwhere is my order\b",
        ],
    ),
    (
        "technical_support",
        [
            r"\bbug\b",
            r"\berror\b",
            r"\bcrash(ing)?\b",
            r"\bnot working\b",
            r"\bbroken\b",
            r"\btechnical\b",
            r"\bissue with\b",
            r"\bcan'?t (access|open|load)\b",
        ],
    ),
    (
        "billing",
        [
            r"\binvoice\b",
            r"\bcharge[ds]?\b",
            r"\bovercharged\b",
            r"\bbilling\b",
            r"\bpayment\b",
            r"\bsubscription\b",
            r"\bfee\b",
            r"\bcredit card\b",
        ],
    ),
    (
        "cancellation",
        [
            r"\bcancel\b",
            r"\bcancel.*subscription\b",
            r"\bclose.*account\b",
            r"\bunsubscribe\b",
            r"\bstop.*service\b",
            r"\bterminate\b",
        ],
    ),
    (
        "account_access",
        [
            r"\bpassword\b",
            r"\breset\b",
            r"\blocke?d? out\b",
            r"\bcan'?t (login|log in)\b",
            r"\bforgot.*password\b",
            r"\baccount.*access\b",
            r"\bsign.*in.*issue\b",
            r"\bcan'?t.*log.*in\b",
        ],
    ),
]

_FALLBACK_INTENT = "general"


def _score_intent(text: str) -> tuple[str, float]:
    """Return (intent, confidence) for the given lowercase text."""
    text_lower = text.lower()
    scores: dict[str, int] = {}

    for intent, patterns in _INTENT_KEYWORDS:
        hit_count = sum(
            1 for p in patterns if re.search(p, text_lower)
        )
        if hit_count:
            scores[intent] = hit_count

    if not scores:
        return _FALLBACK_INTENT, 0.5

    best_intent = max(scores, key=lambda k: scores[k])
    total_patterns = sum(len(p) for _, p in _INTENT_KEYWORDS if _ == best_intent)
    confidence = min(scores[best_intent] / max(total_patterns, 1) + 0.5, 1.0)
    return best_intent, round(confidence, 2)


def classify_intent(state: AgentState) -> AgentState:
    """Classify the body + subject into an intent category.

    Sets: intent, confidence.
    """
    body = state.get("body") or ""
    subject = state.get("subject") or ""
    combined_text = f"{subject} {body}"

    intent, confidence = _score_intent(combined_text)

    return {
        **state,
        "intent": intent,
        "confidence": confidence,
    }
