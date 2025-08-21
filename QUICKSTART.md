# 🚀 Quick Start Guide

Get your Gemini Code Assistant up and running in 3 simple steps!

## Step 1: Install Dependencies 📦

```bash
# Using uv (recommended)
uv sync

# OR using pip
pip install -e .
```

## Step 2: Set Up Your API Key 🔑

### Manual Setup
1. Get API key from: https://aistudio.google.com/app/apikey
2. Create `.env` file:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

## Step 3: Start the Web Interface! 💬

### Web Version (Browser) - FastAPI
```bash
python app.py
# Then open: http://localhost:8000
```

**Features:**
- Beautiful, responsive web interface
- Real-time chat with typing indicators
- Code syntax highlighting
- Conversation history
- Mobile-friendly design

## Example Questions 💡

Try asking:
- "Explain Python decorators"
- "How do I debug IndexError?"
- "What's the difference between lists and tuples?"
- "Show me how to create a REST API"
- "Explain binary search algorithm"

## Need Help? 🆘

- Check `README.md` for detailed documentation
- Follow setup instructions in README.md
- Ensure your API key is valid and has credits
- Verify internet connection
- Clean up project: `python scripts/clean_project.py`

---

**That's it! You're ready to start coding with AI assistance! 🎉**
