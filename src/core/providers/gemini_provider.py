"""
Gemini provider implementation
"""

from __future__ import annotations

from google import genai

from .base import ProviderInterface, estimate_tokens_by_chars, run_in_thread


class GeminiProvider(ProviderInterface):
    def __init__(
        self, api_key: str, model_name: str, max_output_tokens: int = 1024
    ) -> None:
        self._client = genai.Client(api_key=api_key)
        self._model_name = model_name
        self._max_output_tokens = max_output_tokens

    def estimate_tokens(self, text: str) -> int:
        # google-genai does not expose a tokenizer; use heuristic
        return estimate_tokens_by_chars(text)

    async def generate_async(self, prompt: str, max_output_tokens: int) -> str:
        def _generate_sync():
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=prompt,
            )
            return getattr(response, "text", "") or ""

        return await run_in_thread(_generate_sync)
