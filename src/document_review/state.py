from typing import TypedDict, Literal, Optional


class ReviewState(TypedDict):
    document_text: str
    findings: list[dict]
    findings_feedback: Optional[str]
    findings_status: Literal["pending", "approved", "rejected"]
    analysis_attempt: int
    summary_report: str
    delivery_status: Literal["pending", "approved", "rejected"]
    delivery_feedback: Optional[str]
    final_output: str
