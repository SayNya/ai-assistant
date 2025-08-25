"""
Hugging Face Transformers provider implementation
"""

from __future__ import annotations

import os
from typing import Optional

from .base import ProviderInterface, estimate_tokens_by_chars, run_in_thread


class HuggingFaceProvider(ProviderInterface):
    def __init__(
        self,
        model_id: str,
        auth_token: Optional[str] = None,
        device: str = "cpu",
        max_output_tokens: int = 1024,
    ) -> None:
        self._model_id = model_id
        self._auth_token = auth_token or os.getenv("HUGGINGFACE_TOKEN")
        self._device = device
        self._max_output_tokens = max_output_tokens

        # Lazy initialization placeholders
        self._tokenizer = None
        self._pipeline = None
        self._use_inference_api = False

    def _ensure_loaded(self):
        if self._pipeline is not None and self._tokenizer is not None:
            return

        # Try local transformers pipeline first
        try:
            from transformers import AutoTokenizer, pipeline

            self._tokenizer = AutoTokenizer.from_pretrained(
                self._model_id, token=self._auth_token
            )
            self._pipeline = pipeline(
                task="text-generation",
                model=self._model_id,
                tokenizer=self._tokenizer,
                device=-1 if self._device == "cpu" else 0,
                token=self._auth_token,
            )
            self._use_inference_api = False
            return
        except Exception:
            # Fallback to Inference API (hosted) which requires huggingface_hub
            from huggingface_hub import InferenceClient

            self._client = InferenceClient(token=self._auth_token)
            self._use_inference_api = True
            self._tokenizer = None
            self._pipeline = None

    def estimate_tokens(self, text: str) -> int:
        # Prefer tokenizer-based length if available (local mode)
        try:
            self._ensure_loaded()
            if not self._use_inference_api and self._tokenizer is not None:
                return len(self._tokenizer.encode(text))
        except Exception:
            pass
        return estimate_tokens_by_chars(text)

    async def generate_async(self, prompt: str, max_output_tokens: int) -> str:
        def _generate_sync_local():
            self._ensure_loaded()
            outputs = self._pipeline(
                prompt,
                max_new_tokens=max_output_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.95,
                pad_token_id=(
                    self._tokenizer.eos_token_id if self._tokenizer else None
                ),
            )
            if not outputs:
                return ""
            text = outputs[0].get("generated_text", "")
            if text.startswith(prompt):
                text = text[len(prompt) :]
            return text.strip()

        def _generate_sync_inference_api():
            self._ensure_loaded()
            # Use hosted inference to avoid local heavy deps
            result = self._client.text_generation(
                prompt,
                model=self._model_id,
                max_new_tokens=max_output_tokens,
                temperature=0.7,
                top_p=0.95,
            )
            return (result or "").strip()

        # Choose path
        self._ensure_loaded()
        if self._use_inference_api:
            return await run_in_thread(_generate_sync_inference_api)
        return await run_in_thread(_generate_sync_local)
