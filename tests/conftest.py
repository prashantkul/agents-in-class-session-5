import pytest
from langgraph.checkpoint.memory import MemorySaver

from document_review.graph import build_graph


@pytest.fixture
def sample_document():
    return (
        "Acme Corporation Q3 2025 Earnings Report\n\n"
        "Revenue reached $4.2 billion, a 12% year-over-year increase. "
        "Operating margins contracted by 3.2 percentage points to 18.4%. "
        "Enterprise Solutions grew 23% with 47 new contracts over $1M each. "
        "Consumer Products declined 7% due to competition and delayed launches. "
        "Cash flow from operations was $890 million, down 15%. "
        "R&D spending increased 28% to $620 million for AI integration. "
        "Inventory grew 34%, exceeding the 12% revenue growth rate. "
        "A cybersecurity incident cost $12 million in remediation. "
        "Management lowered operating margin guidance to 19-20% from 21-22%."
    )


@pytest.fixture
def checkpointer():
    return MemorySaver()


@pytest.fixture
def compiled_graph(checkpointer):
    builder = build_graph()
    return builder.compile(checkpointer=checkpointer)


@pytest.fixture
def thread_config():
    return {"configurable": {"thread_id": "test-thread-1"}}
