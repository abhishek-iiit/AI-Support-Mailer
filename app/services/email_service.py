"""Email generation service.

Thin orchestration layer between FastAPI routes and the LangGraph workflow.
Owns error handling, thread config, and result extraction.
"""

import structlog

from app.graph.state import AgentState
from app.models.request import EmailRequest
from app.models.response import EmailResponse

logger = structlog.get_logger(__name__)


class EmailService:
    """Wraps the compiled LangGraph and exposes a clean async interface."""

    def __init__(self, graph) -> None:  # type: ignore[type-arg]
        self._graph = graph

    async def generate(self, request: EmailRequest) -> EmailResponse:
        """Run the full workflow and return the structured response.

        Parameters
        ----------
        request:
            Validated EmailRequest from the API layer.

        Returns
        -------
        EmailResponse
            Populated response model on success.

        Raises
        ------
        RuntimeError
            If any graph node sets the error field.
        """
        initial_state: AgentState = {
            "raw_input": request.raw_input,
            "thread_id": request.thread_id or "",
            "messages": [],
        }

        # LangGraph config — enables conversation memory keyed by thread_id
        config = {}
        if request.thread_id:
            config = {"configurable": {"thread_id": request.thread_id}}

        log = logger.bind(thread_id=request.thread_id)
        log.info("email.generation.started")

        result: AgentState = await self._graph.ainvoke(initial_state, config=config)

        if result.get("error"):
            log.error("email.generation.failed", error=result["error"])
            raise RuntimeError(result["error"])

        log.info(
            "email.generation.completed",
            intent=result.get("intent"),
            confidence=result.get("confidence"),
        )

        return EmailResponse(
            subject=result.get("subject", ""),
            sender=result.get("sender", ""),
            intent=result.get("intent", "general"),
            confidence=result.get("confidence", 0.5),
            response=result.get("final_response", ""),
            thread_id=request.thread_id,
            is_email=result.get("is_email", False),
        )
