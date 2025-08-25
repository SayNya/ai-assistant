## Gemini Code Assistant

AI-powered coding assistant chatbot built with FastAPI and Google Gemini, featuring a modern web UI, session-based conversations, configurable history/context windows, and production-ready Docker support.

### Features
- **Web UI**: Polished chat interface with typing indicators, code highlighting, and sidebar stats (`templates/index.html`)
- **API + WebSocket**: REST endpoints and `/ws/{session_id}` for real-time chat
- **Session management**: Per-session chatbot with history limits and context windows
- **Configurable**: Environment-driven settings via `pydantic-settings`
- **Structured logging**: Pretty logs in debug, JSON logs in production
- **Dockerized**: Dev and prod Dockerfiles, compose files, optional Nginx reverse proxy

---

## Quickstart (Windows + uv)

> Requires Python 3.13+. Dependency management uses `uv`.

1) Install `uv` (one-time):

```powershell
python -m pip install --upgrade uv
```

2) Clone and enter the project directory:

```powershell
git clone https://github.com/yourusername/code-assistant.git
Set-Location code-assistant
```

3) Create a `.env` with your settings (at least `GEMINI_API_KEY`):

```powershell
@"
GEMINI_API_KEY=AIza...your_key
GEMINI_MODEL=gemini-2.0-flash
HOST=0.0.0.0
PORT=8000
DEBUG=true
LOG_LEVEL=DEBUG
SECRET_KEY=dev-secret-key-change-in-production
MAX_HISTORY_LENGTH=10
CONTEXT_WINDOW=3
MAX_MESSAGE_LENGTH=2000
"@ | Out-File -FilePath .env -Encoding UTF8 -NoNewline
```

4) Sync dependencies and run the app:

```powershell
uv sync
uv run python -m src.main
```

5) Open the UI: `http://localhost:8000`

---

## Running with Docker

### Development

```powershell
docker compose up --build
```

- Mounts source for hot reload
- Persists virtualenv and logs to volumes
- App at `http://localhost:8000`

### Production

```powershell
docker compose -f docker-compose.prod.yml up --build -d
```

- Exposes port `${PORT:-8000}` → container 8000
- Health check at `/api/health`
- Optional Nginx reverse proxy:

```powershell
docker compose -f docker-compose.prod.yml --profile nginx up --build -d
```

See `DOCKER.md` for more details if needed.

---

## Configuration

Configuration is loaded from environment variables (and `.env`) via `pydantic-settings` in `src/core/config.py`.

- **GEMINI_API_KEY**: Required. Your Google Gemini API key
- **GEMINI_MODEL**: Model name (default: `gemini-2.0-flash`)
- **HOST**: Bind host (default: `0.0.0.0`)
- **PORT**: Bind port (default: `8000`)
- **DEBUG**: Enable debug mode (default: `false`)
- **SECRET_KEY**: Session-related secret (change in production)
- **LOG_LEVEL**: `DEBUG|INFO|WARNING|ERROR|CRITICAL` (default: `INFO`)
- **LOG_FILE**: Optional file path for JSON logs
- **MAX_HISTORY_LENGTH**: Max stored exchanges per session (default: `10`)
- **CONTEXT_WINDOW**: Prior exchanges included in prompt (default: `3`)
- **MAX_MESSAGE_LENGTH**: Max input length (default: `2000`)

Debug mode enables pretty console logs; production logs are JSON. If `LOG_FILE` is set, a rotating JSON log handler is added.

---

## API Overview

Base URL is the server root (default `http://localhost:8000`).

- `GET /` → Renders the chat UI
- `GET /api/health` → Health check
- `POST /api/chat` → Chat with the assistant
  - Headers: optional `X-Session-ID: <uuid>`
  - Body: `{ "message": "your question" }`
  - Response: `{ "response": string, "history_length": number, "session_id": string }`
- `POST /api/clear` → Clears session history (header `X-Session-ID` if present)
- `GET /api/history` → Returns `{ history, count, stats }` for the current session
- `GET /ws/{session_id}` → WebSocket chat (JSON messages: `{ "message": string }`)

Validation and safety checks live in `src/utils/validators.py`.

---

## Project Structure

```text
code_assistant/
  app.py                 # Web-only launcher (runs src.main)
  pyproject.toml         # Project metadata and dependencies (uv-compatible)
  uv.lock                # Locked dependencies
  Dockerfile             # Production image
  Dockerfile.dev         # Development image
  docker-compose*.yml    # Dev and prod compose files
  nginx.conf             # Optional reverse proxy config
  src/
    core/
      config.py          # Env-driven configuration (pydantic-settings)
      chatbot.py         # Gemini client + conversation history
    utils/
      logging_config.py  # Pretty/JSON logging setup
      validators.py      # Input sanitization and key checks
    web.py               # FastAPI app, routes, WebSocket, templates/static
    main.py              # App entry (uvicorn), reload in debug
  templates/
    index.html           # Single-page chat UI
  static/                # (Optional) static assets
  logs/                  # (Optional) log output directory
```

---

## Local Development

```powershell
# Install dependencies
uv sync

# Run with auto-reload in debug (set DEBUG=true in .env)
uv run python -m src.main

# Alternatively, run via the project launcher
uv run python app.py
```

Set environment variables in PowerShell as needed:

```powershell
$env:GEMINI_API_KEY = "AIza..."
$env:DEBUG = "true"
$env:LOG_LEVEL = "DEBUG"
```

---

## Logging

- Console uses pretty formatter when `DEBUG=true`
- File logging (JSON) is enabled when `LOG_FILE` is set; e.g. `logs/app.log`

```powershell
# Example
$env:LOG_FILE = "logs/app.log"
uv run python -m src.main
```

---

## Troubleshooting

- Missing key: ensure `GEMINI_API_KEY` is set and valid (typically starts with `AIza`)
- 500 errors: check server logs; ensure outbound network access to Google APIs
- History not persisting: sessions are in-memory per-process; use sticky sessions or a shared store if you scale out
- Port in use: change `PORT` in `.env` or free the port

---

## Security Notes

- Never commit real API keys. Use `.env` and secrets stores in production
- Change `SECRET_KEY` in production
- Consider enabling the provided Nginx reverse proxy profile with TLS in prod

---

## License

Choose an appropriate license for your use case (MIT/Apache-2.0/etc.) and add it to the repository.

