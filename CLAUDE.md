# CLAUDE.md — WebsiteChat AI

## Project Overview

WebsiteChat AI is a FastAPI application that crawls any public website and enables AI-powered chat about its content using the OpenAI API. Users can enter a URL, the system crawls and extracts content, then provides a conversational interface grounded in that content.

## Architecture Summary

```
app/
  main.py              # FastAPI app entry point
  config.py            # Settings loaded from .env

  routes/
    pages.py           # HTML page routes (Jinja2 templates)
    auth.py            # Signup/login/logout/session API
    website.py         # URL analyze API (SSE streaming progress)
    chat.py            # AI chat API (SSE streaming responses)
    history.py         # History CRUD API

  services/
    crawler.py         # Async website crawler (respects robots.txt)
    content_extractor.py  # Strips HTML → clean text
    openai_service.py  # OpenAI API wrapper (async, streaming)
    knowledge_service.py  # Stores/retrieves crawled website data
    chat_service.py    # Manages conversations in JSON storage

  templates/           # Jinja2 HTML templates
  static/css/          # Custom CSS
  static/js/           # Shared JS utilities

data/
  users.json           # User accounts
  sessions.json        # Active sessions
  websites.json        # Crawled website data + extracted content
  conversations.json   # Chat message history
```

## Dev Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env — set OPENAI_API_KEY

# Run dev server
uvicorn app.main:app --reload --port 8000

# Access app
open http://localhost:8000
```

## Key API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/auth/signup | Create account |
| POST | /api/auth/login | Login, set session cookie |
| POST | /api/auth/logout | Clear session |
| GET | /api/auth/me | Current user info |
| GET | /api/website/analyze | SSE stream — crawl + analyze URL |
| GET | /api/website/{id} | Get website data |
| POST | /api/chat | SSE stream — AI chat response |
| GET | /api/history | User's websites + conversations |

## Data Storage

All data is stored as JSON arrays in `data/`. Each record has an `id` field (uuid hex).

**users.json**: `[{id, email, name, password_hash, created_at}]`
**sessions.json**: `[{token, user_id, created_at, expires_at}]`
**websites.json**: `[{id, user_id, url, pages: [{url, title, text, word_count}], created_at}]`
**conversations.json**: `[{id, user_id, website_id, website_url, name, messages: [{role, content, sources, timestamp}], created_at, updated_at}]`

## Code Style

- Python: type hints everywhere, async/await, clear snake_case naming
- Never expose OPENAI_API_KEY to frontend — all AI calls go through backend
- All file I/O wrapped in try/except
- Use `uuid.uuid4().hex` for IDs
- Templates use Jinja2 with `{{ user }}` context variable (None if unauthenticated)
