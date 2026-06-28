"""
LifeSync — LangGraph Agent Orchestrator
Builds and compiles the 5-node agent graph for life event processing.
"""

from typing import Optional
from agents.state import AgentState
from agents.nodes.eligibility_agent import eligibility_check
from agents.nodes.product_recommender import product_recommendation
from agents.nodes.compliance_agent import compliance_check
from agents.nodes.personalisation_agent import message_personalisation
from agents.nodes.channel_selector import channel_selection

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    print("⚠ LangGraph not available, using sequential fallback")


def _should_continue_after_eligibility(state: AgentState) -> str:
    """Conditional edge: continue only if eligible."""
    result = state.get("eligibility_result", {})
    if result.get("eligible", False):
        return "product_recommendation"
    return "end"


def _should_continue_after_compliance(state: AgentState) -> str:
    """Conditional edge: continue only if compliance approved."""
    result = state.get("compliance_check", {})
    if result.get("approved", False):
        return "message_personalisation"
    return "end"


def build_graph():
    """Build the LangGraph StateGraph with 5 nodes and conditional edges."""
    if not LANGGRAPH_AVAILABLE:
        return None

    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("eligibility_check", eligibility_check)
    graph.add_node("product_recommendation", product_recommendation)
    graph.add_node("compliance_check", compliance_check)
    graph.add_node("message_personalisation", message_personalisation)
    graph.add_node("channel_selection", channel_selection)

    # Set entry point
    graph.set_entry_point("eligibility_check")

    # Add conditional edges
    graph.add_conditional_edges(
        "eligibility_check",
        _should_continue_after_eligibility,
        {
            "product_recommendation": "product_recommendation",
            "end": END,
        }
    )

    graph.add_edge("product_recommendation", "compliance_check")

    graph.add_conditional_edges(
        "compliance_check",
        _should_continue_after_compliance,
        {
            "message_personalisation": "message_personalisation",
            "end": END,
        }
    )

    graph.add_edge("message_personalisation", "channel_selection")
    graph.add_edge("channel_selection", END)

    return graph.compile()


def _sequential_fallback(state: AgentState) -> AgentState:
    """Fallback: run all nodes sequentially without LangGraph."""
    state = eligibility_check(state)
    if not state.get("eligibility_result", {}).get("eligible", False):
        return state

    state = product_recommendation(state)
    state = compliance_check(state)
    if not state.get("compliance_check", {}).get("approved", False):
        return state

    state = message_personalisation(state)
    state = channel_selection(state)
    return state


# Compile graph
_compiled_graph = build_graph()


def process_event(event: dict, customer: dict, features: Optional[dict] = None) -> AgentState:
    """
    Process a life event through the agent pipeline.

    Args:
        event: Life event dict with event_type, confidence_score, etc.
        customer: Customer profile dict
        features: Optional feature explanation dict

    Returns:
        AgentState with full execution trace
    """
    initial_state: AgentState = {
        "customer_id": str(customer.get("id", "")),
        "customer_profile": customer,
        "life_event": event,
        "feature_explanation": features or {},
        "eligibility_result": {},
        "recommended_products": [],
        "compliance_check": {},
        "personalised_message": {},
        "selected_channel": {},
        "final_nudge": {},
        "error": None,
        "execution_trace": [],
    }

    try:
        if _compiled_graph:
            result = _compiled_graph.invoke(initial_state)
        else:
            result = _sequential_fallback(initial_state)
    except Exception as e:
        initial_state["error"] = str(e)
        initial_state["execution_trace"].append({
            "node": "orchestrator",
            "status": "ERROR",
            "details": {"error": str(e)},
        })
        result = initial_state

    return result
