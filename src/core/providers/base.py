"""
Provider base interface and utilities
"""

from __future__ import annotations

import asyncio
from typing import Protocol


class ProviderInterface(Protocol):
    """Protocol for LLM providers"""

    def estimate_tokens(self, text: str) -> int:  # pragma: no cover - simple heuristic
        ...

    async def generate_async(self, prompt: str, max_output_tokens: int) -> str: ...


def estimate_tokens_by_chars(text: str) -> int:
    """Very rough token estimate when no tokenizer is available"""
    if not text:
        return 0
    # Approximate 4 chars per token
    return max(1, len(text) // 4)


async def run_in_thread(func, *args, **kwargs):
    """Run a blocking function in a thread and await the result"""
    return await asyncio.to_thread(func, *args, **kwargs)
