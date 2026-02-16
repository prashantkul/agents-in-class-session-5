import json
import inspect
from unittest.mock import patch, MagicMock

from document_review.nodes import (
    extract_findings,
    generate_summary,
    deliver_report,
    human_review_findings,
    human_approve_delivery,
)


def _mock_llm_response(content):
    response = MagicMock()
    response.content = content
    return response


def test_all_node_functions_exist():
    """Verify all 5 node functions are defined."""
    assert callable(extract_findings)
    assert callable(human_review_findings)
    assert callable(generate_summary)
    assert callable(human_approve_delivery)
    assert callable(deliver_report)


def test_node_functions_accept_state_parameter():
    """Verify all node functions accept a state parameter."""
    for fn in [extract_findings, human_review_findings, generate_summary,
               human_approve_delivery, deliver_report]:
        sig = inspect.signature(fn)
        assert len(sig.parameters) >= 1, f"{fn.__name__} should accept a state parameter"


@patch("document_review.nodes.llm")
def test_extract_findings_returns_list(mock_llm, sample_document):
    findings = [
        {"title": "Revenue Growth", "detail": "12% YoY increase", "severity": "low"},
        {"title": "Margin Decline", "detail": "3.2pp contraction", "severity": "high"},
    ]
    mock_llm.invoke.return_value = _mock_llm_response(json.dumps(findings))

    state = {
        "document_text": sample_document,
        "analysis_attempt": 0,
        "findings_feedback": None,
    }
    result = extract_findings(state)

    assert isinstance(result["findings"], list)
    assert len(result["findings"]) == 2
    for f in result["findings"]:
        assert "title" in f
        assert "detail" in f
        assert "severity" in f


@patch("document_review.nodes.llm")
def test_extract_findings_increments_attempt(mock_llm, sample_document):
    mock_llm.invoke.return_value = _mock_llm_response("[]")

    state = {
        "document_text": sample_document,
        "analysis_attempt": 0,
        "findings_feedback": None,
    }
    result = extract_findings(state)
    assert result["analysis_attempt"] == 1

    state["analysis_attempt"] = 2
    result = extract_findings(state)
    assert result["analysis_attempt"] == 3


@patch("document_review.nodes.llm")
def test_extract_findings_includes_feedback(mock_llm, sample_document):
    mock_llm.invoke.return_value = _mock_llm_response("[]")

    state = {
        "document_text": sample_document,
        "analysis_attempt": 1,
        "findings_feedback": "Focus on financial risks",
    }
    extract_findings(state)

    call_args = mock_llm.invoke.call_args
    messages = call_args[0][0]
    user_msg = messages[1].content
    assert "Focus on financial risks" in user_msg


@patch("document_review.nodes.llm")
def test_generate_summary_produces_markdown(mock_llm):
    mock_llm.invoke.return_value = _mock_llm_response("# Summary Report\n\nFindings...")

    state = {
        "findings": [{"title": "Test", "detail": "Detail", "severity": "low"}],
        "delivery_feedback": None,
    }
    result = generate_summary(state)

    assert isinstance(result["summary_report"], str)
    assert len(result["summary_report"]) > 0


@patch("document_review.nodes.llm")
def test_generate_summary_includes_delivery_feedback(mock_llm):
    mock_llm.invoke.return_value = _mock_llm_response("# Revised Report")

    state = {
        "findings": [{"title": "Test", "detail": "Detail", "severity": "low"}],
        "delivery_feedback": "Add more recommendations",
    }
    generate_summary(state)

    call_args = mock_llm.invoke.call_args
    messages = call_args[0][0]
    user_msg = messages[1].content
    assert "Add more recommendations" in user_msg


def test_deliver_report_sets_final_output():
    state = {"summary_report": "# Final Report\n\nContent here."}
    result = deliver_report(state)
    assert result["final_output"] == state["summary_report"]
