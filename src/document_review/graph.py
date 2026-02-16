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
    """Route after human reviews findings.

    TODO: Implement routing logic:
    - If findings_status == "approved" -> return "generate_summary"
    - If analysis_attempt >= 3 -> return "generate_summary" (force proceed)
    - Otherwise -> return "extract_findings" (re-analyze)
    """
    raise NotImplementedError("TODO: Implement route_after_findings_review")


def route_after_delivery_review(state: ReviewState) -> str:
    """Route after human reviews delivery.

    TODO: Implement routing logic:
    - If delivery_status == "approved" -> return "deliver_report"
    - Otherwise -> return "generate_summary" (revise report)
    """
    raise NotImplementedError("TODO: Implement route_after_delivery_review")


def build_graph() -> StateGraph:
    """Build the document review StateGraph.

    TODO: Wire up the graph:
    1. Create a StateGraph with ReviewState
    2. Add all 5 nodes: extract_findings, human_review_findings,
       generate_summary, human_approve_delivery, deliver_report
    3. Add edges:
       - START -> extract_findings
       - extract_findings -> human_review_findings
       - human_review_findings -> conditional (route_after_findings_review)
         with targets: ["generate_summary", "extract_findings"]
       - generate_summary -> human_approve_delivery
       - human_approve_delivery -> conditional (route_after_delivery_review)
         with targets: ["deliver_report", "generate_summary"]
       - deliver_report -> END
    4. Return the builder (NOT compiled)

    Hint: Use builder.add_conditional_edges(source, routing_fn, [targets])
    """
    raise NotImplementedError("TODO: Implement build_graph")


# Once build_graph is implemented, uncomment these lines:
# builder = build_graph()
# memory = MemorySaver()
# graph = builder.compile(checkpointer=memory)
