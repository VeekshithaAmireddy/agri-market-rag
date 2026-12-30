"""Chat model selection.

Three providers, and the choice is explicit:
  none    - no model. Answers are the best-matching passages with citations.
  ollama  - a local model served by Ollama, through its OpenAI-compatible API.
  openai  - the hosted OpenAI API.

Both API providers go through ChatOpenAI, because Ollama exposes the same
interface. That means one code path and no vendor lock beyond the base URL.
"""
from __future__ import annotations

import os


def build_llm(provider: str, model: str | None = None):
    if provider in ("none", "", None):
        return None

    from langchain_openai import ChatOpenAI

    if provider == "ollama":
        return ChatOpenAI(
            model=model or os.environ.get("OLLAMA_MODEL", "qwen2.5:3b"),
            base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
            temperature=0,
        )
    if provider == "openai":
        if not os.environ.get("OPENAI_API_KEY"):
            raise SystemExit("set OPENAI_API_KEY, or use --provider none / --provider ollama")
        return ChatOpenAI(model=model or "gpt-4o-mini", temperature=0)
    raise SystemExit(f"unknown provider {provider!r}: use none, ollama or openai")
