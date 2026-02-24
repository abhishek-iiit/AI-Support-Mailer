"""Node 3: Select Template.

Looks up the pre-defined response template for the classified intent
and attaches its rendered instructions to the state.
"""

from app.graph.state import AgentState
from app.templates.email_templates import registry


def select_template(state: AgentState) -> AgentState:
    """Select and attach the appropriate email template.

    Sets: template (rendered string combining tone + instructions).
    """
    intent = state.get("intent") or "general"
    tmpl = registry.get(intent)

    # Render a structured prompt fragment for the LLM
    rendered = (
        f"Tone: {tmpl.tone}\n\n"
        f"Instructions:\n{tmpl.instructions}\n\n"
        f"Opening line: {tmpl.opening}\n\n"
        f"Closing line: {tmpl.closing}"
    )

    return {
        **state,
        "template": rendered,
    }
