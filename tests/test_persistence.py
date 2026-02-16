import json
from unittest.mock import patch, MagicMock

from langgraph.checkpoint.memory import MemorySaver

from document_review.graph import build_graph


def _mock_llm_response(content):
    response = MagicMock()
    response.content = content
    return response


MOCK_FINDINGS = [
    {"title": "Revenue Growth", "detail": "12% YoY increase", "severity": "low"},
    {"title": "Margin Decline", "detail": "3.2pp contraction", "severity": "high"},
]


@patch("document_review.nodes.llm")
def test_state_persists_across_invocations(mock_llm, sample_document):
    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(MOCK_FINDINGS))

    checkpointer = MemorySaver()
    config = {"configurable": {"thread_id": "persist-test-1"}}

    graph1 = build_graph().compile(checkpointer=checkpointer)
    initial_input = {
        "document_text": sample_document,
        "findings": [],
        "findings_feedback": None,
        "findings_status": "pending",
        "analysis_attempt": 0,
        "summary_report": "",
        "delivery_status": "pending",
        "delivery_feedback": None,
        "final_output": "",
    }
    list(graph1.stream(initial_input, config, stream_mode="updates"))

    graph2 = build_graph().compile(checkpointer=checkpointer)
    state = graph2.get_state(config)
    assert state.values.get("findings") is not None
    assert len(state.values["findings"]) > 0
    assert state.next == ("human_review_findings",)


@patch("document_review.nodes.llm")
def test_checkpoint_contains_findings(mock_llm, compiled_graph, thread_config, sample_document):
    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(MOCK_FINDINGS))

    initial_input = {
        "document_text": sample_document,
        "findings": [],
        "findings_feedback": None,
        "findings_status": "pending",
        "analysis_attempt": 0,
        "summary_report": "",
        "delivery_status": "pending",
        "delivery_feedback": None,
        "final_output": "",
    }
    list(compiled_graph.stream(initial_input, thread_config, stream_mode="updates"))

    state = compiled_graph.get_state(thread_config)
    findings = state.values.get("findings", [])
    assert len(findings) == 2
    assert findings[0]["title"] == "Revenue Growth"
    assert findings[1]["severity"] == "high"


@patch("document_review.nodes.llm")
def test_thread_isolation(mock_llm, sample_document):
    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(MOCK_FINDINGS))

    checkpointer = MemorySaver()
    graph = build_graph().compile(checkpointer=checkpointer)

    initial_input = {
        "document_text": sample_document,
        "findings": [],
        "findings_feedback": None,
        "findings_status": "pending",
        "analysis_attempt": 0,
        "summary_report": "",
        "delivery_status": "pending",
        "delivery_feedback": None,
        "final_output": "",
    }

    config_a = {"configurable": {"thread_id": "thread-a"}}
    config_b = {"configurable": {"thread_id": "thread-b"}}

    list(graph.stream(initial_input, config_a, stream_mode="updates"))

    different_findings = [{"title": "Other Finding", "detail": "Different", "severity": "medium"}]
    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(different_findings))
    list(graph.stream(initial_input, config_b, stream_mode="updates"))

    state_a = graph.get_state(config_a)
    state_b = graph.get_state(config_b)

    assert state_a.values["findings"][0]["title"] == "Revenue Growth"
    assert state_b.values["findings"][0]["title"] == "Other Finding"
