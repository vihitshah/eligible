"""LLM provider callables for extract_with_llm.

Each provider returns a callable (prompt, text) -> JSON string.
API keys come from environment variables only, never from code.
"""
from __future__ import annotations

import os
from typing import Callable

# Haiku is Anthropic's cheapest/fastest tier, built for extraction.
# At ~$0.10/$0.50 per million input/output tokens, one posting costs
# well under a tenth of a cent.
ANTHROPIC_MODEL = "claude-haiku-5-5"


def anthropic_llm(model: str = ANTHROPIC_MODEL,
                  client=None) -> Callable[[str, str], str]:
    """Return an LLM callable backed by the Anthropic Messages API.

    Reads ANTHROPIC_API_KEY from the environment. `client` is injectable
    so tests can pass a fake without network or a real key.
    """
    if client is None:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Run: "
                "export ANTHROPIC_API_KEY=sk-ant-... "
                "(never commit the key)")
        import anthropic  # lazy: baseline-only users need no SDK

        client = anthropic.Anthropic()

    def call(prompt: str, text: str) -> str:
        message = client.messages.create(
            model=model,
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"{prompt}\n\nPosting:\n{text}\n\n"
                           "Respond with JSON only, no markdown fences.",
            }],
        )
        # content is a list of blocks; take the text ones.
        return "".join(
            block.text for block in message.content
            if getattr(block, "type", None) == "text"
        )

    return call
