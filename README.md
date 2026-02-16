# LangGraph HITL Document Review Agent

A Human-in-the-Loop document review agent built with LangGraph, featuring two interrupt points for human oversight, SQLite persistence, and LangSmith tracing.

## Architecture

```mermaid
graph LR
    A[START] --> B[extract_findings]
    B --> C[human_review_findings]
    C -->|approved| D[generate_summary]
    C -->|rejected & attempts < 3| B
    C -->|rejected & attempts >= 3| D
    D --> E[human_approve_delivery]
    E -->|approved| F[deliver_report]
    E -->|rejected| D
    F --> G[END]
```

**Interrupt Points:**
1. **human_review_findings** — Reviewer examines extracted findings and approves or requests re-analysis
2. **human_approve_delivery** — Reviewer approves the final summary report or requests revisions

## Setup

### 1. Create conda environment

```bash
conda create -n hitl-review python=3.11 -y
conda activate hitl-review
```

### 2. Install dependencies

```bash
pip install -e ".[dev]"
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys:
#   ANTHROPIC_API_KEY=sk-ant-...
#   LANGCHAIN_API_KEY=lsv2_...
```

## Run with LangGraph Studio

```bash
langgraph dev
```

This launches the Studio UI where you can:
1. Submit a document for review
2. See extracted findings at the first interrupt
3. Approve or reject with feedback
4. Review the generated summary at the second interrupt
5. Approve delivery or request revisions

## Run Tests

```bash
pytest tests/ -v
```

Tests mock all LLM calls so no API keys are needed for testing.

## LangSmith Traces

When `LANGCHAIN_TRACING_V2=true`, every run is traced in LangSmith:

1. Go to [smith.langchain.com](https://smith.langchain.com)
2. Open the **document-review-hitl** project
3. Each graph execution shows:
   - Node-by-node execution timeline
   - LLM call inputs/outputs with latency
   - State transitions and interrupt points
   - Human feedback at each review step

## Project Structure

```
src/document_review/
├── state.py    # ReviewState TypedDict schema
├── nodes.py    # Node functions (extract, summarize, deliver) + interrupt nodes
├── graph.py    # StateGraph wiring and compilation
└── config.py   # LangSmith & model configuration
```
