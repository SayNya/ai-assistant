"""
Validation utilities
"""

import re
from typing import Optional


def validate_api_key(api_key: Optional[str]) -> bool:
    """Validate Gemini API key format"""
    if not api_key:
        return False

    # Basic validation - Gemini API keys typically start with "AIza"
    if not api_key.startswith("AIza"):
        return False

    # Check length (typical length is around 39 characters)
    if len(api_key) < 30 or len(api_key) > 50:
        return False

    # Check for valid characters (alphanumeric and some special chars)
    if not re.match(r"^[A-Za-z0-9_-]+$", api_key):
        return False

    return True


def validate_user_input(
    user_input: str, max_length: int = 2000
) -> tuple[bool, Optional[str]]:
    """Validate user input for chat"""
    if not user_input:
        return False, "Input cannot be empty"

    if not user_input.strip():
        return False, "Input cannot be only whitespace"

    if len(user_input) > max_length:
        return False, f"Input too long. Maximum {max_length} characters allowed"

    # Check for potential injection attempts
    suspicious_patterns = [
        r"<script.*?>.*?</script>",
        r"javascript:",
        r"data:text/html",
        r"vbscript:",
    ]

    for pattern in suspicious_patterns:
        if re.search(pattern, user_input, re.IGNORECASE):
            return False, "Input contains potentially unsafe content"

    return True, None


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations"""
    # Remove or replace unsafe characters
    safe_filename = re.sub(r'[<>:"/\\|?*]', "_", filename)

    # Remove leading/trailing whitespace and dots
    safe_filename = safe_filename.strip(". ")

    # Ensure it's not empty
    if not safe_filename:
        safe_filename = "untitled"

    # Limit length
    if len(safe_filename) > 255:
        safe_filename = safe_filename[:255]

    return safe_filename
