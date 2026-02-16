import json
from unittest.mock import patch, MagicMock

from langgraph.types import Command

from document_review.nodes import extract_findings


def _mock_llm_response(content):
    response = MagicMock()
    response.content = content
    return response


MOCK_FINDINGS = [
    {"title": "Revenue Growth", "detail": "12% YoY increase", "severity": "low"},
    {"title": "Margin Decline", "detail": "3.2pp contraction", "severity": "high"},
]


@patch("document_review.nodes.llm")
def test_first_interrupt_pauses_at_review(mock_llm, compiled_graph, thread_config, sample_document):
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

    events = list(compiled_graph.stream(initial_input, thread_config, stream_mode="updates"))

    state = compiled_graph.get_state(thread_config)
    assert state.next == ("human_review_findings",)
    assert len(state.values.get("findings", [])) > 0


@patch("document_review.nodes.llm")
def test_resume_after_approval(mock_llm, compiled_graph, thread_config, sample_document):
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

    mock_llm.invoke.return_value = _mock_llm_response("# Summary Report")
    list(compiled_graph.stream(
        Command(resume={"status": "approved"}),
        thread_config,
        stream_mode="updates",
    ))

    state = compiled_graph.get_state(thread_config)
    assert state.values["findings_status"] == "approved"
    assert state.next == ("human_approve_delivery",)


@patch("document_review.nodes.llm")
def test_resume_after_rejection(mock_llm, compiled_graph, thread_config, sample_document):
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

    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(MOCK_FINDINGS))
    list(compiled_graph.stream(
        Command(resume={"status": "rejected", "feedback": "need more detail"}),
        thread_config,
        stream_mode="updates",
    ))

    state = compiled_graph.get_state(thread_config)
    assert state.values["findings_feedback"] == "need more detail"
    assert state.next == ("human_review_findings",)


@patch("document_review.nodes.llm")
def test_second_interrupt_pauses_at_delivery(mock_llm, compiled_graph, thread_config, sample_document):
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

    mock_llm.invoke.return_value = _mock_llm_response("# Summary Report\n\nContent")
    list(compiled_graph.stream(
        Command(resume={"status": "approved"}),
        thread_config,
        stream_mode="updates",
    ))

    state = compiled_graph.get_state(thread_config)
    assert state.next == ("human_approve_delivery",)
    assert len(state.values.get("summary_report", "")) > 0


@patch("document_review.nodes.llm")
def test_max_retry_forces_proceed(mock_llm, compiled_graph, thread_config, sample_document):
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

    for _ in range(2):
        mock_llm.invoke.return_value = _mock_llm_response(json.dumps(MOCK_FINDINGS))
        list(compiled_graph.stream(
            Command(resume={"status": "rejected", "feedback": "try again"}),
            thread_config,
            stream_mode="updates",
        ))

    mock_llm.invoke.return_value = _mock_llm_response("# Summary")
    list(compiled_graph.stream(
        Command(resume={"status": "rejected", "feedback": "still not good"}),
        thread_config,
        stream_mode="updates",
    ))

    state = compiled_graph.get_state(thread_config)
    assert state.next == ("human_approve_delivery",)
