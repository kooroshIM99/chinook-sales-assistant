"""Chinook Sales Assistant graph factory."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph.checkpoint.base import BaseCheckpointSaver

from models import strong_model
from subagents import build_subagents
from tools.chart import render_chart
from tools.html import markdown_to_html
from tools.mail import normalize_mcp_tools

logger = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent

SYSTEM_PROMPT = """You are Jane Peacock's Chinook sales assistant. Follow the operating manual
loaded from /AGENTS.md and load the matching playbook from /skills/ before substantive work.
Coordinate specialists with the task tool, use the QuickJS eval tool for exact quote arithmetic,
and never bypass approval gates. Current deliverables belong under /outputs/."""

MAIL_SERVER = {
    "transport": "streamable_http",
    "url": os.getenv("MAIL_MCP_URL", "http://127.0.0.1:5002/mcp"),
}

_backend = FilesystemBackend(root_dir=str(HERE), virtual_mode=True)

_permissions = [
    FilesystemPermission(operations=["read", "write"], paths=["/.env"], mode="deny"),
    FilesystemPermission(operations=["read", "write"], paths=["/.git/**"], mode="deny"),
    FilesystemPermission(operations=["write"], paths=["/outputs/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]


async def build_graph(*, checkpointer: BaseCheckpointSaver[Any] | bool | None = None):
    """Discover MCP tools and assemble the complete Deep Agent graph."""
    client = MultiServerMCPClient({"mock-mail": MAIL_SERVER})
    # MCP adapters return multimodal content blocks. Flatten text responses so
    # OpenAI-compatible providers receive a conventional ToolMessage payload.
    mail_tools = normalize_mcp_tools(await client.get_tools())
    enable_search = bool(os.getenv("TAVILY_API_KEY"))
    if not enable_search:
        logger.warning("TAVILY_API_KEY not set; genre-researcher is disabled")

    graph = create_deep_agent(
        model=strong_model,
        tools=[markdown_to_html, render_chart],
        system_prompt=SYSTEM_PROMPT,
        subagents=build_subagents(
            _backend,
            enable_search=enable_search,
            mail_tools=mail_tools,
        ),
        skills=["/skills/"],
        memory=["/AGENTS.md"],
        backend=_backend,
        permissions=_permissions,
        middleware=[CodeInterpreterMiddleware(timeout=8.0, mode="thread")],
        checkpointer=checkpointer,
        name="chinook-sales-assistant",
    )
    return graph.with_config({"recursion_limit": 80})


async def make_graph():
    """Factory loaded by langgraph dev."""
    return await build_graph()
