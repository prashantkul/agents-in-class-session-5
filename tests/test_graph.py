import inspect

from langgraph.graph import START, END

from document_review.graph import (
    build_graph,
    route_after_findings_review,
    route_after_delivery_review,
)


def test_graph_has_all_nodes():
    builder = build_graph()
    node_names = set(builder.nodes.keys())
    expected = {
        "extract_findings",
        "human_review_findings",
        "generate_summary",
        "human_approve_delivery",
        "deliver_report",
    }
    assert expected.issubset(node_names), f"Missing nodes: {expected - node_names}"


def test_graph_entry_point():
    builder = build_graph()
    edges = builder.edges
    assert (START, "extract_findings") in edges


def test_graph_compiles(compiled_graph):
    assert compiled_graph is not None


def test_graph_edges():
    builder = build_graph()
    edges = builder.edges
    assert ("extract_findings", "human_review_findings") in edges
    assert ("generate_summary", "human_approve_delivery") in edges
    assert ("deliver_report", END) in edges


def test_route_after_findings_approved():
    state = {"findings_status": "approved", "analysis_attempt": 1}
    assert route_after_findings_review(state) == "generate_summary"


def test_route_after_findings_rejected():
    state = {"findings_status": "rejected", "analysis_attempt": 1}
    assert route_after_findings_review(state) == "extract_findings"


def test_route_after_findings_max_attempts():
    state = {"findings_status": "rejected", "analysis_attempt": 3}
    assert route_after_findings_review(state) == "generate_summary"


def test_route_after_delivery_approved():
    state = {"delivery_status": "approved"}
    assert route_after_delivery_review(state) == "deliver_report"


def test_route_after_delivery_rejected():
    state = {"delivery_status": "rejected"}
    assert route_after_delivery_review(state) == "generate_summary"


def test_routing_functions_have_correct_signatures():
    sig1 = inspect.signature(route_after_findings_review)
    assert "state" in sig1.parameters

    sig2 = inspect.signature(route_after_delivery_review)
    assert "state" in sig2.parameters
