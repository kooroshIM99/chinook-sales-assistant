from __future__ import annotations

import asyncio

from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from tools.mail import mcp_result_text, normalize_mcp_tools


class MessageInput(BaseModel):
    message_id: str


def test_mcp_result_text_flattens_text_blocks() -> None:
    assert mcp_result_text([{"type": "text", "text": '{"id":"msg-1"}', "id": "x"}]) == (
        '{"id":"msg-1"}'
    )


def test_normalized_mcp_tool_returns_plain_text() -> None:
    async def fake_mcp(message_id: str):
        return [{"type": "text", "text": f'{{"id":"{message_id}"}}', "id": "block"}]

    original = StructuredTool.from_function(
        coroutine=fake_mcp,
        name="mail_read_message",
        description="Read mail",
        args_schema=MessageInput,
    )
    wrapped = normalize_mcp_tools([original])[0]
    result = asyncio.run(wrapped.ainvoke({"message_id": "msg-1"}))
    assert result == '{"id":"msg-1"}'
    assert wrapped.name == "mail_read_message"
    assert wrapped.metadata == {"transport": "mcp"}
