#!/usr/bin/env python3
"""
FastAPI application entry point for Gemini Code Assistant
"""

import logging
import sys

import uvicorn

from .core.config import Config
from .utils.logging_config import setup_logging
from .web import create_app


def create_app_instance():
    """Create app instance for uvicorn reload mode"""
    config = Config.load_config()
    setup_logging(config.log_level, config.log_file, config.debug)
    return create_app(config)


def main():
    """Main entry point for the FastAPI application"""
    try:
        # Load configuration
        config = Config.load_config()

        # Setup logging
        setup_logging(config.log_level, config.log_file, config.debug)
        logger = logging.getLogger(__name__)

        logger.info("Starting Gemini Code Assistant FastAPI server...")
        logger.info(f"Configuration: {config.to_dict()}")

        # Create FastAPI app
        app = create_app(config)

        # Start server
        if config.debug:
            # Use import string for reload mode
            uvicorn.run(
                "src.main:create_app_instance",
                host=config.host,
                port=config.port,
                log_level=config.log_level.lower(),
                reload=True,
                reload_dirs=["src"],
                access_log=True,
                factory=True,
            )
        else:
            # Use app object for production
            uvicorn.run(
                app,
                host=config.host,
                port=config.port,
                log_level=config.log_level.lower(),
                reload=False,
                access_log=True,
            )

    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("💡 Please check your environment variables:")
        print("   - GEMINI_API_KEY: Your Google Gemini API key")
        print("   - Check README.md for setup instructions")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down server...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
