"""Adapters that keep MCP as the transport while normalizing tool results."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.tools import BaseTool, StructuredTool


def mcp_result_text(value: Any) -> str:
    """Flatten MCP content blocks to ordinary text for OpenAI-compatible models."""
    if isinstance(value, str):
        return value
    if isinstance(value, tuple) and value:
        return mcp_result_text(value[0])
    if isinstance(value, list):
        parts: list[str] = []
        for block in value:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
            elif getattr(block, "type", None) == "text":
                parts.append(str(getattr(block, "text", "")))
            else:
                parts.append(json.dumps(block, ensure_ascii=False, default=str))
        return "\n".join(part for part in parts if part)
    return json.dumps(value, ensure_ascii=False, default=str)


def normalize_mcp_tools(tools: list[BaseTool]) -> list[BaseTool]:
    """Wrap MCP tools so their content-block responses become plain ToolMessage text."""
    normalized: list[BaseTool] = []
    for original in tools:

        async def call_original(_tool: BaseTool = original, **kwargs: Any) -> str:
            return mcp_result_text(await _tool.ainvoke(kwargs))

        normalized.append(
            StructuredTool.from_function(
                coroutine=call_original,
                name=original.name,
                description=original.description,
                args_schema=original.args_schema,
                infer_schema=False,
                response_format="content",
                metadata={**(original.metadata or {}), "transport": "mcp"},
            )
        )
    return normalized
