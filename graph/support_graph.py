from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from graph.state import SupportState
from nodes.classifier_node import classifier_node
from nodes.hr_node import hr_node
from nodes.finance_node import finance_node
from nodes.tech_node import tech_node
from nodes.retry_node import retry_node
from utils.router import route_query, route_after_retry


def build_support_graph():
    """
    Builds and returns the compiled LangGraph
    Customer Support Bot with conditional routing.
    """

    # --- Initialize graph with state schema ---
    graph = StateGraph(SupportState)

    # ─────────────────────────────────────────
    # ADD NODES
    # ─────────────────────────────────────────
    graph.add_node("classifier", classifier_node)
    graph.add_node("hr", hr_node)
    graph.add_node("finance", finance_node)
    graph.add_node("tech", tech_node)
    graph.add_node("retry", retry_node)

    # ─────────────────────────────────────────
    # SET ENTRY POINT
    # ─────────────────────────────────────────
    graph.set_entry_point("classifier")

    # ─────────────────────────────────────────
    # ADD EDGES
    # ─────────────────────────────────────────

    # classifier → conditional routing
    graph.add_conditional_edges(
        "classifier",
        route_query,
        {
            "hr":      "hr",
            "finance": "finance",
            "tech":    "tech",
            "retry":   "retry"
        }
    )

    # hr → END (always)
    graph.add_edge("hr", END)

    # finance → END (always)
    graph.add_edge("finance", END)

    # tech → END (always)
    graph.add_edge("tech", END)

    # retry → conditional:
    #   retry_count < max → back to classifier
    #   retry_count >= max OR fallback → END
    graph.add_conditional_edges(
        "retry",
        route_after_retry,
        {
            "classifier": "classifier",
            "end":        END
        }
    )

    # ─────────────────────────────────────────
    # COMPILE WITH CHECKPOINTER
    # ─────────────────────────────────────────
    memory = MemorySaver()
    compiled = graph.compile(checkpointer=memory)

    return compiled


def get_thread_config(thread_id: str = "support_session_1") -> dict:
    """
    Returns thread config for graph invocation.
    Same thread_id maintains conversation across turns.
    """
    return {"configurable": {"thread_id": thread_id}}