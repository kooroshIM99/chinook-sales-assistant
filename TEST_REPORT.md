# Verification Report

Verified locally on 2026-08-14 using Conda environment `ai_agent` with Python 3.11.11,
`deepagents==0.6.12`, `langgraph==1.2.11`, and model `gpt-5.6-luna` through the configured
OpenAI-compatible endpoint. LangSmith tracing was disabled.

## Deterministic suite

- 16 pytest tests passed.
- SQL schema and Jane territory reads passed.
- SQL writes, PRAGMA, and multiple statements were rejected.
- New-customer creation was scoped to SupportRepId 3 and idempotent in a temporary DB.
- Mock inbox reset/read/draft behavior passed.
- HTML and PNG generation passed, including unsafe-path rejection.
- All three Skill frontmatters and the LangGraph configuration parsed successfully.
- Ruff lint passed after formatting.

## Live model and tool compatibility

- Basic completion returned the requested greeting.
- OpenAI-compatible function calling returned a valid structured tool call through the Responses
  API. Explicit `reasoning_effort` is omitted because GapGPT rejects it when LangChain uses its
  Chat Completions compatibility path for some structured-output turns.
- Deep Agent graph assembly and a no-tool model invocation passed.
- Tavily returned current results with source URLs.

## RFQ — existing customer

Input: `msg-rfq-luis-001`.

- Inbox MCP message read: passed.
- Customer and exact track prices from Chinook: passed.
- QuickJS integer-cent calculation: subtotal $54.45, 5% discount $2.72, total $51.73.
- Independent quote review: PASS with no issues.
- `mail_create_draft` emitted a real HITL interrupt: passed.
- Approved draft was persisted and not sent: passed.
- One JSONL audit record was written: passed.

## RFQ — new customer

Input: `msg-rfq-new-002`, with an isolated temporary copy of the database.

- Missing customer detected: passed.
- `add_customer` emitted a real HITL interrupt: passed.
- Approved customer was created as Ada Moreno with SupportRepId 3: passed.
- $9.90 quote calculation and review: passed.
- A strict regression run emitted both consequential actions in order:
  `add_customer`, then `mail_create_draft`.
- Both actions produced real, separate approve/edit/reject interrupts and resumed successfully
  after approval: passed.

## Territory report

- 21 Jane customers across 10 countries.
- 146 lifetime invoices and $833.04 lifetime revenue.
- Historical cutoff correctly anchored to maximum InvoiceDate: 2025-12-22.
- Markdown report generated with methodology and SQL evidence.
- PNG chart generated and validated as a 1483×883 image.

## Weekly newsletter

- Rock, Latin, and Metal researchers executed as parallel task calls.
- Six distinct live source links included.
- Six catalog recommendations included with TrackIds.
- Standalone responsive HTML generated and parsed successfully.

## HTTP deployment

- `start.sh` activated Conda environment `ai_agent`.
- Mock MCP started on port 5002.
- LangGraph API started on port 2024.
- `/ok` returned `{"ok": true}`.
- Server exposed graph ID `agent`.
- A real SDK run through HTTP returned `HTTP_OK`.
- Both ports were confirmed stopped after shutdown.
