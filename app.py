#!/usr/bin/env python3
"""
Main entry point for Gemini Code Assistant (Web-only)
"""

import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import and run the web server
from src.main import main

if __name__ == "__main__":
    main()
