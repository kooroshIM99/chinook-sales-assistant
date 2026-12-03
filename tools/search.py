"""Bounded Tavily web search for newsletter research."""

from __future__ import annotations

import json
import os

from dotenv import load_dotenv
from langchain_core.tools import tool
from tavily import TavilyClient

load_dotenv()


@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Search the current web for music news and return concise results with URLs and dates."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is not configured")
    count = max(1, min(max_results, 8))
    response = TavilyClient(api_key=api_key).search(
        query=query,
        search_depth="advanced",
        max_results=count,
        topic="news",
        include_answer=False,
        include_raw_content=False,
    )
    results = [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
            "published_date": item.get("published_date"),
            "score": item.get("score"),
        }
        for item in response.get("results", [])
    ]
    return json.dumps(results, ensure_ascii=False)
