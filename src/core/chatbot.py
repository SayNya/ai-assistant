"""
Enhanced Gemini chatbot with better architecture and features
"""

import logging
from typing import Dict, List, Optional

from google import genai

from .config import Config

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
    """Enhanced Gemini chatbot with better architecture"""

    def __init__(self, config: Optional[Config] = None):
        """Initialize the chatbot"""
        self.config = config or Config.load_config()

        self.client = genai.Client(api_key=self.config.gemini_api_key)
        self.history = ConversationHistory(max_length=self.config.max_history_length)

        logger.info(
            f"Initialized Gemini chatbot with model: {self.config.gemini_model}"
        )

    async def get_response(
        self,
        user_input: str,
        include_history: bool = True,
        system_prompt: Optional[str] = None,
    ) -> str:
        """Get response from Gemini AI"""
        # Validate input first - these should be raised to the caller
        if not user_input.strip():
            raise ValueError("User input cannot be empty")

        if len(user_input) > self.config.max_message_length:
            raise ValueError(
                f"Message too long. Max length: {self.config.max_message_length}"
            )

        try:
            # Build prompt with context
            prompt_parts = []

            if system_prompt:
                prompt_parts.append(f"System: {system_prompt}")

            if include_history and len(self.history) > 0:
                context = self.history.get_context(self.config.context_window)
                if context:
                    prompt_parts.append(f"Previous conversation:\n{context}")

            prompt_parts.append(f"Current question: {user_input}")
            final_prompt = "\n\n".join(prompt_parts)

            logger.debug(f"Sending prompt to Gemini: {final_prompt[:100]}...")

            # Get response from Gemini
            response = self.client.models.generate_content(
                model=self.config.gemini_model, contents=final_prompt
            )

            assistant_response = response.text

            # Store in history
            self.history.add_exchange(user_input, assistant_response)

            logger.info(
                f"Generated response for user input (length: {len(assistant_response)})"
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
    ) -> str:
        """Synchronous version of get_response for backward compatibility"""
        import asyncio

        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        return loop.run_until_complete(
            self.get_response(user_input, include_history, system_prompt)
        )

    def clear_history(self):
        """Clear conversation history"""
        self.history.clear()
        logger.info("Conversation history cleared")

    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics"""
        return {
            "total_exchanges": len(self.history),
            "model": self.config.gemini_model,
            "max_history": self.config.max_history_length,
            "context_window": self.config.context_window,
        }

    @property
    def conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history for backward compatibility"""
        return self.history.messages
