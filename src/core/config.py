"""
Configuration management for the Gemini Code Assistant
"""

from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """Configuration class for the application using pydantic-settings"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # API Configuration
    gemini_api_key: str = Field(..., description="Google Gemini API key")
    gemini_model: str = Field(
        default="gemini-2.0-flash", description="Gemini model to use"
    )
    provider: str = Field(
        default="gemini", description="Default provider: 'gemini' or 'huggingface'"
    )
    huggingface_token: Optional[str] = Field(
        default=None, description="Hugging Face API token (optional)"
    )
    huggingface_model: str = Field(
        default="deepseek-ai/DeepSeek-V3.1",
        description="Default Hugging Face model id",
    )

    # Web Server Configuration
    host: str = Field(default="0.0.0.0", description="Host to bind the web server")
    port: int = Field(default=8000, description="Port to bind the web server")
    debug: bool = Field(default=False, description="Enable debug mode")
    secret_key: str = Field(
        default="dev-secret-key-change-in-production",
        description="Secret key for session management",
    )

    # Chat Configuration
    max_history_length: int = Field(
        default=10, description="Maximum number of messages to keep in chat history"
    )
    context_window: int = Field(
        default=3, description="Number of previous messages to include as context"
    )
    max_message_length: int = Field(
        default=2000, description="Maximum length of a single message"
    )
    max_input_tokens: int = Field(
        default=8192, description="Maximum input tokens allowed per request"
    )
    max_output_tokens: int = Field(
        default=1024, description="Maximum output tokens per response"
    )
    token_trim_strategy: str = Field(
        default="trim_history",
        description="How to handle over-limit prompts: 'trim_history' or 'truncate_input'",
    )

    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is a valid Python logging level"""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v.upper()

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """Validate port is in valid range"""
        if not 1 <= v <= 65535:
            raise ValueError("port must be between 1 and 65535")
        return v

    @field_validator("max_history_length", "context_window", "max_message_length")
    @classmethod
    def validate_positive_int(cls, v: int) -> int:
        """Validate that integer fields are positive"""
        if v <= 0:
            raise ValueError("Value must be positive")
        return v

    @classmethod
    def load_config(cls, env_file: Optional[str] = None) -> "Config":
        """Load configuration with custom env file support"""
        if env_file:
            return cls(_env_file=env_file)

        # Try to load from common locations
        env_files = [".env"]
        try:
            # Only try home directory if it can be determined
            home_env_file = Path.home() / ".code_assistant" / ".env"
            env_files.append(str(home_env_file))
        except (RuntimeError, OSError):
            # Skip home directory if it can't be determined (e.g., in test environments)
            pass

        for env_file_path in env_files:
            if Path(env_file_path).exists():
                return cls(_env_file=env_file_path)

        # Return with default env file if none found
        return cls()

    def to_dict(self) -> dict:
        """Convert configuration to dictionary, excluding sensitive data"""
        return {
            "provider": self.provider,
            "gemini_model": self.gemini_model,
            "huggingface_model": self.huggingface_model,
            "host": self.host,
            "port": self.port,
            "debug": self.debug,
            "max_history_length": self.max_history_length,
            "context_window": self.context_window,
            "max_message_length": self.max_message_length,
            "max_input_tokens": self.max_input_tokens,
            "max_output_tokens": self.max_output_tokens,
            "log_level": self.log_level,
        }
