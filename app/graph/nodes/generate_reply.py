"""Node 4: Generate Reply.

Invokes the Gemini LLM via LangChain to produce a professional
customer support email response, guided by the selected template.
"""

import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import get_settings
from app.graph.state import AgentState

_SYSTEM_PROMPT = """\
You are an expert customer support specialist for a professional company.
Your task is to write a complete, empathetic, and professional email response
to the customer based on the context provided.

Rules:
- Write in clear, polite, and professional English.
- Keep the response concise (150–250 words unless more detail is essential).
- Do NOT add placeholder text like [Agent Name] — sign off as "Customer Support Team".
- Do NOT include email headers (Subject:, From:, etc.) in your response.
- Return ONLY the email body text.
"""


def _build_user_prompt(state: AgentState) -> str:
    """Construct the user-facing prompt from state."""
    lines = [
        f"Customer Subject: {state.get('subject', 'N/A')}",
        f"Customer Message:\n{state.get('body', '')}",
        "",
        "--- Response Template Guidance ---",
        state.get("template", ""),
        "",
        "Write the full email response body:",
    ]
    return "\n".join(lines)


def _clean_response(text: str) -> str:
    """Strip any accidental email headers or markdown artifacts."""
    # Remove lines that look like headers
    text = re.sub(r"^(subject|from|to|date)\s*:.*$", "", text, flags=re.IGNORECASE | re.MULTILINE)
    # Remove markdown bold/italic
    text = re.sub(r"\*{1,2}(.+?)\*{1,2}", r"\1", text)
    return text.strip()


def generate_reply(state: AgentState) -> AgentState:
    """Call the LLM to produce the final email response.

    Sets: draft_response, final_response.
    On LLM failure, sets error and leaves final_response empty.
    """
    settings = get_settings()

    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            temperature=settings.llm_temperature,
            max_output_tokens=settings.llm_max_tokens,
            google_api_key=settings.google_api_key,
        )

        messages = [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=_build_user_prompt(state)),
        ]

        response = llm.invoke(messages)
        draft = response.content if isinstance(response.content, str) else str(response.content)
        final = _clean_response(draft)

        return {
            **state,
            "draft_response": draft,
            "final_response": final,
            "error": None,
        }

    except Exception as exc:  # noqa: BLE001
        return {
            **state,
            "draft_response": "",
            "final_response": "",
            "error": f"LLM generation failed: {exc}",
        }
