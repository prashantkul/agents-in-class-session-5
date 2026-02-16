from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from document_review.state import ReviewState
from document_review.nodes import (
    extract_findings,
    human_review_findings,
    generate_summary,
    human_approve_delivery,
    deliver_report,
)


def route_after_findings_review(state: ReviewState) -> str:
    if state["findings_status"] == "approved":
        return "generate_summary"
    if state.get("analysis_attempt", 0) >= 3:
        return "generate_summary"
    return "extract_findings"


def route_after_delivery_review(state: ReviewState) -> str:
    if state["delivery_status"] == "approved":
        return "deliver_report"
    return "generate_summary"


def build_graph() -> StateGraph:
    builder = StateGraph(ReviewState)

    builder.add_node("extract_findings", extract_findings)
    builder.add_node("human_review_findings", human_review_findings)
    builder.add_node("generate_summary", generate_summary)
    builder.add_node("human_approve_delivery", human_approve_delivery)
    builder.add_node("deliver_report", deliver_report)

    builder.add_edge(START, "extract_findings")
    builder.add_edge("extract_findings", "human_review_findings")
    builder.add_conditional_edges(
        "human_review_findings",
        route_after_findings_review,
        ["generate_summary", "extract_findings"],
    )
    builder.add_edge("generate_summary", "human_approve_delivery")
    builder.add_conditional_edges(
        "human_approve_delivery",
        route_after_delivery_review,
        ["deliver_report", "generate_summary"],
    )
    builder.add_edge("deliver_report", END)

    return builder


builder = build_graph()
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)
