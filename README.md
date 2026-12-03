![Chinook Sales Assistant: architecture overview](docs/assets/overview.svg)

# Chinook Sales Assistant

**From an RFQ to an auditable quote draft, with database evidence and human approval.**

Python · Deep Agents · LangGraph · MCP · SQLite · QuickJS

A sales-assistant capstone built around the Chinook sample database. It coordinates restricted specialists to process mock quote requests, verify customers and catalog prices, calculate totals, and save a reviewed draft after approval. It also produces territory reports and music newsletters.

The interesting part is the **division of authority**: the coordinator plans the work, while database access, inbox access, and quote review have separate responsibilities.

## Architecture

```mermaid
flowchart TD
  User[Sales task] --> Coordinator[Deep Agent coordinator]
  Coordinator --> Analyst[Chinook analyst]
  Coordinator --> Inbox[Inbox manager]
  Coordinator --> Reviewer[Quote reviewer]
  Coordinator --> Research[Optional genre researcher]
  Analyst --> DB[(SQLite sample database)]
  Inbox --> Mail[Mock Mail MCP]
  Coordinator --> Math[QuickJS arithmetic]
  Reviewer --> Approval[Human approval interrupt]
  Approval --> Draft[Saved draft and audit ledger]
```

## Workflows

| Workflow | Behavior |
| --- | --- |
| RFQ quote | Read the mock message, find customer and catalog evidence, calculate totals, review, and request approval before saving a draft. |
| New customer | Request approval before creating a customer assigned to the sales representative. |
| Territory report | Use database evidence for customer, invoice, and revenue reporting. |
| Weekly newsletter | Combine catalog recommendations with optional current genre research. |

The mock integration **saves drafts; it does not send email**. The two consequential actions, `add_customer` and `mail_create_draft`, are separate approval interrupts.

## Setup

Requires Python 3.11–3.13 and `uv`. Tavily is optional.

```bash
uv sync
cp .env.example .env
```

Set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL_NAME`. Keep `LANGSMITH_TRACING=false` for a local run unless tracing is deliberately configured. Set `TAVILY_API_KEY` only when using live genre research.

Initialize the mock inbox and start its server:

```bash
uv run python mcp/send_to_inbox.py --reset
uv run python mcp/server.py
```

In a second terminal:

```bash
uv run langgraph dev --host 127.0.0.1 --port 2024 --no-browser
```

The Mail MCP uses port 5002; the LangGraph deployment uses port 2024 and graph ID `agent`. The existing `start.sh` wraps this workflow for a local Conda environment named `ai_agent`; the commands above avoid assuming that environment name.

For the optional bundled chat UI:

```bash
cd frontend
pnpm install
cd apps/web
pnpm exec next dev -H 127.0.0.1 -p 3000
```

## Try a task

```text
Process only inbox message msg-rfq-luis-001 as an RFQ.
```

Inspect the tool evidence and the approval interrupt before accepting the draft. The bundled Chinook database and mock mail data are required for these sample identifiers.

## Verification

```bash
uv run --with pytest pytest -q tests
```

**Recorded local audit — 2026-12-03:** 19 deterministic tests passed. They cover the project contract, mail adapters and storage, output generation, and SQL boundaries. The earlier [verification report](TEST_REPORT.md) records separate historical live runs; those runs were not repeated during this audit.

## Implementation and attribution

The application-specific work lives in [agent.py](agent.py), [subagents.py](subagents.py), [tools](tools/), [MCP integration](mcp/), and [workflow skills](skills/). Deep Agents and LangGraph provide the underlying runtime. The frontend is based on Agent Chat UI, and Chinook is the sample dataset; the project does not claim authorship of those foundations.
