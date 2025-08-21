# 🤖 Gemini Code Assistant

[![Python Version](https://img.shields.io/badge/python-3.13+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![Code Style](https://img.shields.io/badge/code%20style-black-black.svg)](https://github.com/psf/black)

A powerful, modern AI-powered chatbot built with Google's Gemini AI that helps with coding questions, debugging, and programming advice. Features a beautiful web interface with real-time communication.

## ✨ Features

### 🧠 **AI-Powered Assistance**
- **Advanced Code Help**: Explanations, debugging, best practices, algorithms
- **Context Awareness**: Maintains conversation history for better responses
- **Multi-Language Support**: Help with Python, JavaScript, C++, and more
- **Real-time Responses**: Fast, accurate answers powered by Gemini 2.0 Flash

### 🖥️ **Web Interface**
- **Beautiful Web UI**: FastAPI-powered web interface with real-time chat
- **WebSocket Support**: Real-time communication for instant responses
- **Mobile Responsive**: Works perfectly on desktop and mobile devices

### 🏗️ **Production-Ready Architecture**
- **Modular Design**: Clean separation of concerns with proper package structure
- **Configuration Management**: Environment-based configuration system
- **Comprehensive Logging**: Structured logging with rotation and levels
- **Error Handling**: Robust error handling and validation

### 🔒 **Security & Performance**
- **Secure API Key Management**: Environment-based key management
- **Input Validation**: Comprehensive input sanitization and validation
- **Session Management**: Isolated user sessions in web interface
- **Rate Limiting Ready**: Built for production deployment

## 🚀 Quick Start

### 1. **Installation**

```bash
# Clone the repository
git clone <repository-url>
cd code_assistant

# Install dependencies
uv sync
# OR
pip install -e .

# Install development dependencies (optional)
pip install -e ".[dev]"
```

### 2. **Configuration**

#### Setup Instructions

#### Manual Setup
1. Get your API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a `.env` file:
```bash
GEMINI_API_KEY=your_actual_api_key_here
SECRET_KEY=your_secret_key_for_sessions
```

### 3. **Run the Web Interface**

#### 🌐 **Web Interface (FastAPI)**
```bash
# Start the web server
python app.py

# Then open: http://localhost:8000
```

## 🏗️ Project Structure

```
code_assistant/
├── src/                         # Source code package
│   ├── core/                    # Core business logic
│   │   ├── chatbot.py          # Enhanced chatbot with async support
│   │   └── config.py           # Configuration management
│   ├── web.py                  # FastAPI web interface
│   ├── main.py                 # Web application entry point
│   └── utils/                   # Utility modules
│       ├── logging_config.py   # Logging configuration
│       └── validators.py       # Input validation
├── templates/                   # HTML templates
│   └── index.html              # Modern web interface
├── static/                      # Static assets (CSS, JS, images)
├── app.py                       # Main application entry point
├── pyproject.toml              # Project configuration
├── .gitignore                  # Git ignore patterns
└── README.md                   # This file
```

## 💻 Web Interface Features

### 🎨 **Modern Design**
- **Beautiful UI**: Clean, modern interface with smooth animations
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Dark/Light Theme**: Automatic theme adaptation
- **Code Highlighting**: Syntax highlighting for code blocks
- **Markdown Support**: Rich text formatting in responses

### ⚡ **Real-time Features**
- **WebSocket Communication**: Instant message delivery
- **Typing Indicators**: See when AI is processing your request
- **Live Statistics**: Real-time conversation statistics
- **Session Management**: Persistent conversations across page reloads

### 🛠️ **Advanced Features**
- **Code Block Formatting**: Automatic code highlighting with Prism.js
- **Message History**: Searchable conversation history
- **Export Conversations**: Download chat history
- **Keyboard Shortcuts**: Efficient keyboard navigation

## 🔧 Development


### **Environment Variables**

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *Required* | Your Google Gemini API key |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model to use |
| `HOST` | `0.0.0.0` | Server host address |
| `PORT` | `8000` | Server port |
| `DEBUG` | `false` | Enable debug mode |
| `SECRET_KEY` | *Auto-generated* | Session encryption key |
| `MAX_HISTORY_LENGTH` | `10` | Maximum conversation history |
| `CONTEXT_WINDOW` | `3` | Number of previous exchanges for context |
| `MAX_MESSAGE_LENGTH` | `2000` | Maximum message length |
| `LOG_LEVEL` | `INFO` | Logging level |
| `LOG_FILE` | *None* | Log file path (optional) |

## 💡 Usage Examples

### **Web Interface**
The web interface provides powerful AI assistance with rich features:
- Real-time typing indicators
- Code syntax highlighting
- Conversation history sidebar
- Mobile-responsive design
- Session persistence

**Example interaction:**
- Ask: "Explain Python decorators"
- Get beautifully formatted responses with syntax highlighting
- Continue the conversation with context awareness

## 🤝 Example Questions

### **Programming Concepts**
- "Explain Python decorators with examples"
- "What's the difference between `==` and `is` in Python?"
- "How do closures work in JavaScript?"

### **Debugging Help**
- "Why am I getting IndexError in my loop?"
- "How do I fix memory leaks in C++?"
- "My async function isn't working, what's wrong?"

### **Best Practices**
- "What are Python naming conventions?"
- "How to structure a REST API?"
- "Best practices for error handling?"

### **Algorithms & Data Structures**
- "Explain binary search algorithm"
- "When should I use a hash table vs array?"
- "How does quicksort work?"

## 🚀 Deployment

### **🐳 Docker Deployment (Recommended)**

The easiest way to deploy is using Docker:

```bash
# Development environment
docker-compose up -d

# Production environment
docker-compose -f docker-compose.prod.yml up -d

# With nginx reverse proxy
docker-compose -f docker-compose.prod.yml --profile nginx up -d
```

📖 **See [DOCKER.md](DOCKER.md) for complete Docker deployment guide**

### **Manual Production Deployment**
```bash
# Install production dependencies
pip install -e .

# Set production environment variables
export GEMINI_API_KEY=your_api_key
export SECRET_KEY=your_secret_key
export DEBUG=false

# Run with gunicorn (recommended)
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app

# Or run directly
python app.py
```


## 📝 API Documentation

When running the web interface, automatic API documentation is available at:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔒 Security

- **API Key Protection**: Keys stored in environment variables only
- **Input Validation**: Comprehensive input sanitization
- **Session Security**: Secure session management
- **Error Handling**: No sensitive data exposed in errors

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check this README and inline code documentation
- **Issues**: Report bugs and feature requests on GitHub
- **Configuration Help**: Check README.md for setup instructions

---

**Built with ❤️ using Google Gemini AI, FastAPI, and modern Python practices**