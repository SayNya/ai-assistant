"""
Enhanced chatbot with provider abstraction (Gemini, Hugging Face) and token limits
"""

import logging
from typing import Dict, List, Optional

from .config import Config
from .providers.base import ProviderInterface
from .providers.gemini_provider import GeminiProvider
from .providers.hf_provider import HuggingFaceProvider

logger = logging.getLogger(__name__)


class ConversationHistory:
    """Manages conversation history with configurable limits"""

    def __init__(self, max_length: int = 10):
        self.max_length = max_length
        self.messages: List[Dict[str, str]] = []

    def add_exchange(self, user_message: str, assistant_response: str):
        """Add a user-assistant exchange to history"""
        self.messages.append({"user": user_message, "assistant": assistant_response})

        # Trim history if it exceeds max length
        if len(self.messages) > self.max_length:
            self.messages = self.messages[-self.max_length :]

    def get_context(self, window_size: int = 3) -> str:
        """Get recent conversation context for the AI"""
        if not self.messages or window_size <= 0:
            return ""

        recent_messages = self.messages[-window_size:]
        context_parts = []

        for msg in recent_messages:
            context_parts.append(f"User: {msg['user']}")
            context_parts.append(f"Assistant: {msg['assistant']}")

        return "\n".join(context_parts)

    def clear(self):
        """Clear conversation history"""
        self.messages.clear()

    def __len__(self):
        return len(self.messages)


class GeminiChatbot:
    """Chatbot wrapper that can switch between providers and handle token limits"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config.load_config()
        self.history = ConversationHistory(max_length=self.config.max_history_length)

        # Active provider state
        self._provider_name: str = ""
        self._provider_model: str = ""
        self._provider: Optional[ProviderInterface] = None

        # Initialize default provider
        self._ensure_provider(
            self.config.provider, self._get_default_model(self.config.provider)
        )

        logger.info(
            f"Initialized chatbot with provider={self._provider_name} model={self._provider_model}"
        )

    def _get_default_model(self, provider: str) -> str:
        if provider == "huggingface":
            return self.config.huggingface_model
        return self.config.gemini_model

    def _ensure_provider(self, provider: Optional[str], model: Optional[str]):
        """Create or update the active provider instance if needed"""
        provider_to_use = (provider or self.config.provider).lower()
        model_to_use = model or self._get_default_model(provider_to_use)

        if (
            self._provider is not None
            and provider_to_use == self._provider_name
            and model_to_use == self._provider_model
        ):
            return

        if provider_to_use == "gemini":
            self._provider = GeminiProvider(
                api_key=self.config.gemini_api_key,
                model_name=model_to_use,
                max_output_tokens=self.config.max_output_tokens,
            )
        elif provider_to_use == "huggingface":
            self._provider = HuggingFaceProvider(
                model_id=model_to_use,
                auth_token=self.config.huggingface_token,
                max_output_tokens=self.config.max_output_tokens,
            )
        else:
            raise ValueError("Unsupported provider. Use 'gemini' or 'huggingface'.")

        self._provider_name = provider_to_use
        self._provider_model = model_to_use
        logger.info(
            f"Using provider={self._provider_name} model={self._provider_model}"
        )

    async def get_response(
        self,
        user_input: str,
        include_history: bool = True,
        system_prompt: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ) -> str:
        """Get response from the active AI provider with token handling"""
        # Validate input first - these should be raised to the caller
        if not user_input.strip():
            raise ValueError("User input cannot be empty")

        if len(user_input) > self.config.max_message_length:
            raise ValueError(
                f"Message too long. Max length: {self.config.max_message_length}"
            )

        try:
            # Select provider/model if overridden
            self._ensure_provider(provider, model)

            # Build prompt with context
            prompt_parts: List[str] = []
            if system_prompt:
                prompt_parts.append(f"System: {system_prompt}")

            if include_history and len(self.history) > 0:
                context = self.history.get_context(self.config.context_window)
                if context:
                    prompt_parts.append(f"Previous conversation:\n{context}")

            prompt_parts.append(f"Current question: {user_input}")
            final_prompt = "\n\n".join(prompt_parts)

            # Token handling: trim if needed
            final_prompt = self._enforce_token_limits(final_prompt)

            logger.debug(
                f"Sending prompt to {self._provider_name}:{self._provider_model}: {final_prompt[:120]}..."
            )

            # Generate response via provider
            assistant_response = await self._provider.generate_async(
                prompt=final_prompt, max_output_tokens=self.config.max_output_tokens
            )

            # Store in history
            self.history.add_exchange(user_input, assistant_response)

            logger.info(
                f"Generated response (len={len(assistant_response)}) using {self._provider_name}:{self._provider_model}"
            )
            return assistant_response

        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            logger.error(error_msg)
            return f"I apologize, but I encountered an error: {str(e)}. Please check your API key and internet connection."

    def get_response_sync(
        self,
        user_input: str,
        include_history: bool = True,
        system_prompt: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ) -> str:
        """Synchronous version of get_response for backward compatibility"""
        import asyncio

        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        return loop.run_until_complete(
            self.get_response(
                user_input,
                include_history=include_history,
                system_prompt=system_prompt,
                provider=provider,
                model=model,
            )
        )

    def clear_history(self):
        """Clear conversation history"""
        self.history.clear()
        logger.info("Conversation history cleared")

    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics"""
        return {
            "total_exchanges": len(self.history),
            "provider": self._provider_name,
            "model": self._provider_model,
            "max_history": self.config.max_history_length,
            "context_window": self.config.context_window,
        }

    @property
    def conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history for backward compatibility"""
        return self.history.messages

    def _enforce_token_limits(self, prompt: str) -> str:
        """Ensure prompt fits within max_input_tokens using configured strategy"""
        if not self._provider:
            return prompt

        max_tokens = self.config.max_input_tokens
        estimated = self._provider.estimate_tokens(prompt)
        if estimated <= max_tokens:
            return prompt

        # Try trimming history first if strategy demands
        if self.config.token_trim_strategy == "trim_history" and len(self.history) > 0:
            # Iteratively reduce history window
            for window in range(max(0, self.config.context_window - 1), -1, -1):
                context = self.history.get_context(window)
                parts: List[str] = []
                # We do not include system prompt here as we don't have it anymore
                if context:
                    parts.append(f"Previous conversation:\n{context}")
                # Keep the last question from the original prompt
                # Extract user question after last double newline marker
                question_prefix = "Current question:"
                last_line = prompt.split("\n\n")[-1]
                current_question = (
                    last_line
                    if last_line.startswith(question_prefix)
                    else question_prefix
                )
                parts.append(current_question)
                candidate = "\n\n".join(parts)
                if self._provider.estimate_tokens(candidate) <= max_tokens:
                    return candidate

        # Fallback: truncate the prompt by characters approximately
        # Use a rough ratio of 4 chars per token if provider cannot estimate more precisely
        approx_chars_per_token = 4
        target_chars = max_tokens * approx_chars_per_token
        if len(prompt) > target_chars:
            return prompt[-target_chars:]
        return prompt
