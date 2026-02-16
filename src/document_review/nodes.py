import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.types import interrupt

from document_review.config import MODEL_NAME
from document_review.state import ReviewState


llm = ChatAnthropic(model=MODEL_NAME)


def extract_findings(state: ReviewState) -> dict:
    document = state["document_text"]
    attempt = state.get("analysis_attempt", 0) + 1
    feedback = state.get("findings_feedback")

    system_prompt = (
        "You are a document review expert. Extract key findings from the document. "
        "Return a JSON array of objects, each with keys: "
        '"title" (string), "detail" (string), "severity" ("high", "medium", or "low"). '
        "Return ONLY the JSON array, no other text."
    )

    user_prompt = f"Document to analyze:\n\n{document}"
    if feedback:
        user_prompt += f"\n\nPrevious feedback to incorporate:\n{feedback}"

    response = llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)],
        config={"run_name": "extract_findings_llm"},
    )

    try:
        findings = json.loads(response.content)
    except json.JSONDecodeError:
        content = response.content
        start = content.find("[")
        end = content.rfind("]") + 1
        if start != -1 and end > start:
            findings = json.loads(content[start:end])
        else:
            findings = [{"title": "Parse Error", "detail": content, "severity": "medium"}]

    return {
        "findings": findings,
        "findings_status": "pending",
        "analysis_attempt": attempt,
    }


def human_review_findings(state: ReviewState) -> dict:
    response = interrupt({
        "findings": state["findings"],
        "attempt": state.get("analysis_attempt", 1),
    })

    return {
        "findings_status": response.get("status", "approved"),
        "findings_feedback": response.get("feedback"),
    }


def generate_summary(state: ReviewState) -> dict:
    findings = state["findings"]
    delivery_feedback = state.get("delivery_feedback")

    findings_text = json.dumps(findings, indent=2)

    system_prompt = (
        "You are a report writer. Generate a comprehensive markdown summary report "
        "from the provided findings. Include an executive summary, detailed findings "
        "organized by severity, and recommendations."
    )

    user_prompt = f"Findings to summarize:\n\n{findings_text}"
    if delivery_feedback:
        user_prompt += f"\n\nRevision feedback:\n{delivery_feedback}"

    response = llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)],
        config={"run_name": "generate_summary_llm"},
    )

    return {"summary_report": response.content}


def human_approve_delivery(state: ReviewState) -> dict:
    response = interrupt({
        "summary_report": state["summary_report"],
    })

    return {
        "delivery_status": response.get("status", "approved"),
        "delivery_feedback": response.get("feedback"),
    }


def deliver_report(state: ReviewState) -> dict:
    return {"final_output": state["summary_report"]}
