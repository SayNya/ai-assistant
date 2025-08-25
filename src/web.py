"""
FastAPI web interface for the Gemini Code Assistant
"""

import logging
import uuid
from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from .core.chatbot import GeminiChatbot
from .core.config import Config
from .utils.logging_config import get_logger

logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    """Chat message model"""

    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    provider: Optional[str] = Field(
        default=None, description="Provider to use: 'gemini' or 'huggingface'"
    )
    model: Optional[str] = Field(default=None, description="Model name / id to use")


class ChatResponse(BaseModel):
    """Chat response model"""

    response: str = Field(..., description="AI response")
    history_length: int = Field(..., description="Number of exchanges in history")
    session_id: str = Field(..., description="Session identifier")


class WebInterface:
    """FastAPI web interface for the chatbot"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config.load_config()
        self.app = FastAPI(
            title="Gemini Code Assistant",
            description="AI-powered coding assistant chatbot using Google Gemini",
            version="0.2.0",
        )

        # Session management
        self.sessions: Dict[str, GeminiChatbot] = {}

        # Get logger for web interface
        self.logger = get_logger(__name__)

        # Setup templates and static files
        self._setup_templates()
        self._setup_routes()

        logger.info("FastAPI web interface initialized")

    def _setup_templates(self):
        """Setup Jinja2 templates and static files"""
        # Find templates directory - now at project root
        project_root = Path(__file__).parent.parent
        template_dir = project_root / "templates"
        static_dir = project_root / "static"

        # Create directories if they don't exist
        template_dir.mkdir(exist_ok=True)
        static_dir.mkdir(exist_ok=True)

        self.templates = Jinja2Templates(directory=str(template_dir))

        # Mount static files if directory exists
        if static_dir.exists():
            self.app.mount(
                "/static", StaticFiles(directory=str(static_dir)), name="static"
            )

    def _get_or_create_session(
        self, session_id: Optional[str] = None
    ) -> tuple[str, GeminiChatbot]:
        """Get existing session or create new one"""
        if not session_id or session_id not in self.sessions:
            session_id = str(uuid.uuid4())
            try:
                self.sessions[session_id] = GeminiChatbot(self.config)
                logger.info(f"Created new session: {session_id}")
            except Exception as e:
                logger.error(f"Failed to create chatbot session: {e}")
                raise HTTPException(
                    status_code=500, detail=f"Failed to initialize chatbot: {str(e)}"
                )

        return session_id, self.sessions[session_id]

    def _setup_routes(self):
        """Setup FastAPI routes"""

        @self.app.get("/", response_class=HTMLResponse)
        async def index(request: Request):
            """Serve the main chat interface"""
            return self.templates.TemplateResponse(
                "index.html", {"request": request, "config": self.config.to_dict()}
            )

        @self.app.post("/api/chat", response_model=ChatResponse)
        async def chat(message: ChatMessage, request: Request):
            """Handle chat requests"""
            # Get session ID from headers or create new
            session_id = request.headers.get("X-Session-ID")
            session_id, chatbot = self._get_or_create_session(session_id)

            try:
                response = await chatbot.get_response(
                    message.message,
                    provider=message.provider,
                    model=message.model,
                )

                return ChatResponse(
                    response=response,
                    history_length=len(chatbot.conversation_history),
                    session_id=session_id,
                )
            except Exception as e:
                logger.error(f"Chat error for session {session_id}: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/api/clear")
        async def clear_history(request: Request):
            """Clear conversation history"""
            session_id = request.headers.get("X-Session-ID")
            if session_id and session_id in self.sessions:
                self.sessions[session_id].clear_history()
                logger.info(f"Cleared history for session: {session_id}")
                return {
                    "message": "History cleared successfully",
                    "session_id": session_id,
                }

            return {"message": "No active session found"}

        @self.app.get("/api/history")
        async def get_history(request: Request):
            """Get conversation history"""
            session_id = request.headers.get("X-Session-ID")
            if session_id and session_id in self.sessions:
                chatbot = self.sessions[session_id]
                return {
                    "history": chatbot.conversation_history,
                    "count": len(chatbot.conversation_history),
                    "stats": chatbot.get_conversation_stats(),
                }

            return {"history": [], "count": 0, "stats": {}}

        @self.app.get("/api/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "version": "0.2.0",
                "active_sessions": len(self.sessions),
            }

        @self.app.websocket("/ws/{session_id}")
        async def websocket_endpoint(websocket: WebSocket, session_id: str):
            """WebSocket endpoint for real-time communication"""
            await websocket.accept()
            logger.info(f"WebSocket connection established for session: {session_id}")

            # Get or create session
            session_id, chatbot = self._get_or_create_session(session_id)

            try:
                while True:
                    # Receive message
                    data = await websocket.receive_json()
                    user_message = data.get("message", "").strip()

                    if not user_message:
                        await websocket.send_json({"error": "Message cannot be empty"})
                        continue

                    # Send typing indicator
                    await websocket.send_json(
                        {"type": "typing", "message": "AI is thinking..."}
                    )

                    try:
                        # Get AI response
                        response = await chatbot.get_response(user_message)

                        # Send response
                        await websocket.send_json(
                            {
                                "type": "response",
                                "response": response,
                                "history_length": len(chatbot.conversation_history),
                                "session_id": session_id,
                            }
                        )

                    except Exception as e:
                        logger.error(f"WebSocket chat error: {e}")
                        await websocket.send_json(
                            {"type": "error", "error": f"Error: {str(e)}"}
                        )

            except WebSocketDisconnect:
                logger.info(f"WebSocket connection closed for session: {session_id}")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await websocket.close()


def create_app(config: Optional[Config] = None) -> FastAPI:
    """Create and configure FastAPI application"""
    web_interface = WebInterface(config)
    return web_interface.app


# For running with uvicorn
app = create_app()
