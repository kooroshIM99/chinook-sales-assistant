"""Model configuration for the Chinook sales assistant."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


def build_model() -> ChatOpenAI:
    """Build the OpenAI-compatible model configured in .env."""
    required = ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL_NAME")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

    return ChatOpenAI(
        model=os.environ["LLM_MODEL_NAME"],
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ["LLM_BASE_URL"],
        max_retries=2,
        timeout=120,
        # Prefer Responses API. LangChain can still internally use Chat
        # Completions for some structured-output turns, so reasoning_effort is
        # deliberately omitted: GapGPT rejects function/structured tools plus
        # reasoning_effort on that compatibility path.
        use_responses_api=True,
    )


model = build_model()
strong_model = build_model()
