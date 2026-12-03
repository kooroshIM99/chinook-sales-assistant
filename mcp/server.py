"""Streamable HTTP MCP server exposing a mock Gmail-style inbox."""

from __future__ import annotations

import json

from mail_store import create_draft, list_drafts, list_messages, read_message, reset
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "chinook-mock-mail",
    instructions="Mock mail for Jane Peacock. Drafts are never sent.",
    host="127.0.0.1",
    port=5002,
    streamable_http_path="/mcp",
    stateless_http=True,
    json_response=True,
)


@mcp.tool()
def mail_list_messages(unread_only: bool = False, query: str | None = None) -> str:
    """List inbox message headers, optionally only unread or matching a text query."""
    return json.dumps(list_messages(unread_only=unread_only, query=query), ensure_ascii=False)


@mcp.tool()
def mail_read_message(message_id: str, mark_read: bool = True) -> str:
    """Read one complete inbox message by ID and optionally mark it read."""
    return json.dumps(read_message(message_id, mark_read=mark_read), ensure_ascii=False)


@mcp.tool()
def mail_create_draft(to: str, subject: str, body: str, in_reply_to: str | None = None) -> str:
    """Save an email draft for Jane to review. This never sends the email."""
    return json.dumps(
        create_draft(to=to, subject=subject, body=body, in_reply_to=in_reply_to),
        ensure_ascii=False,
    )


@mcp.tool()
def mail_list_drafts() -> str:
    """List all currently saved email drafts."""
    return json.dumps(list_drafts(), ensure_ascii=False)


@mcp.tool()
def mail_reset_demo() -> str:
    """Reset the mock inbox and drafts to the demo seed. Use only for explicit test requests."""
    return json.dumps(reset(), ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
