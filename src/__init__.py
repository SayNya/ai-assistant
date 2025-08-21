"""
Gemini Code Assistant - AI-powered coding chatbot
"""

__version__ = "0.2.0"
__author__ = "Code Assistant Team"
__description__ = "AI-powered coding assistant chatbot using Google Gemini"

from .core.chatbot import GeminiChatbot
from .core.config import Config

__all__ = ["GeminiChatbot", "Config"]
