"""LangGraph workflow builder.

Assembles the four processing nodes into a compiled StateGraph.

Graph topology (linear):
  parse_input → classify_intent → select_template → generate_reply → END

The graph is compiled once at startup and reused for all requests.
"""

from langgraph.graph import END, StateGraph

from app.graph.nodes.classify_intent import classify_intent
from app.graph.nodes.generate_reply import generate_reply
from app.graph.nodes.parse_input import parse_input
from app.graph.nodes.select_template import select_template
from app.graph.state import AgentState

# Node name constants — use these everywhere to avoid magic strings
NODE_PARSE = "parse_input"
NODE_CLASSIFY = "classify_intent"
NODE_TEMPLATE = "select_template"
NODE_GENERATE = "generate_reply"


def build_graph() -> StateGraph:
    """Build and compile the customer support email generation graph.

    Returns
    -------
    CompiledStateGraph
        A compiled, ready-to-invoke LangGraph workflow.
    """
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node(NODE_PARSE, parse_input)
    graph.add_node(NODE_CLASSIFY, classify_intent)
    graph.add_node(NODE_TEMPLATE, select_template)
    graph.add_node(NODE_GENERATE, generate_reply)

    # Define the linear execution path
    graph.set_entry_point(NODE_PARSE)
    graph.add_edge(NODE_PARSE, NODE_CLASSIFY)
    graph.add_edge(NODE_CLASSIFY, NODE_TEMPLATE)
    graph.add_edge(NODE_TEMPLATE, NODE_GENERATE)
    graph.add_edge(NODE_GENERATE, END)

    return graph.compile()
