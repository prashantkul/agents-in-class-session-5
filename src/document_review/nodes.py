import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.types import interrupt

from document_review.config import MODEL_NAME
from document_review.state import ReviewState


llm = ChatAnthropic(model=MODEL_NAME)


def extract_findings(state: ReviewState) -> dict:
    """Extract key findings from the document using an LLM.

    TODO: Implement this node:
    1. Read document_text from state
    2. Increment analysis_attempt
    3. Build a system prompt instructing the LLM to extract findings as JSON
       - Each finding should have: title (str), detail (str), severity (high/medium/low)
    4. If findings_feedback exists (re-analysis), include it in the user prompt
    5. Call the LLM and parse the JSON response
    6. Return dict with: findings (list[dict]), findings_status ("pending"), analysis_attempt (int)

    Hint: Use llm.invoke([SystemMessage(...), HumanMessage(...)]) with
          config={"run_name": "extract_findings_llm"} for LangSmith tracing.
    """
    raise NotImplementedError("TODO: Implement extract_findings")


def human_review_findings(state: ReviewState) -> dict:
    """Interrupt node: pause for human review of extracted findings.

    TODO: Implement this node:
    1. Call interrupt() with the findings and attempt number to pause execution
       - interrupt({"findings": state["findings"], "attempt": state["analysis_attempt"]})
    2. The return value of interrupt() is the human's response dict
       - Expected shape: {"status": "approved"|"rejected", "feedback": "optional text"}
    3. Return dict with: findings_status and findings_feedback from the response
    """
    raise NotImplementedError("TODO: Implement human_review_findings")


def generate_summary(state: ReviewState) -> dict:
    """Generate a markdown summary report from approved findings.

    TODO: Implement this node:
    1. Read findings from state and convert to text
    2. Build a system prompt for report generation
    3. If delivery_feedback exists (revision loop), include it as guidance
    4. Call the LLM with config={"run_name": "generate_summary_llm"}
    5. Return dict with: summary_report (str)
    """
    raise NotImplementedError("TODO: Implement generate_summary")


def human_approve_delivery(state: ReviewState) -> dict:
    """Interrupt node: pause for human approval of the summary report.

    TODO: Implement this node:
    1. Call interrupt() with the summary_report to pause execution
       - interrupt({"summary_report": state["summary_report"]})
    2. The return value of interrupt() is the human's response dict
       - Expected shape: {"status": "approved"|"rejected", "feedback": "optional text"}
    3. Return dict with: delivery_status and delivery_feedback from the response
    """
    raise NotImplementedError("TODO: Implement human_approve_delivery")


def deliver_report(state: ReviewState) -> dict:
    """Finalize and deliver the approved report.

    TODO: Implement this node:
    1. Set final_output to the approved summary_report
    2. Return dict with: final_output (str)
    """
    raise NotImplementedError("TODO: Implement deliver_report")
