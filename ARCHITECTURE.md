# ARCHITECTURE.md — WebsiteChat AI

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser                              │
│  HTML + Tailwind CSS + Vanilla JS                           │
│  SSE connections for streaming (analysis + chat)            │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP / SSE
┌──────────────────▼──────────────────────────────────────────┐
│                   FastAPI (app/main.py)                      │
│                                                             │
│  Routes: /pages  /auth  /website  /chat  /history          │
│                                                             │
│  Services:                                                  │
│  ┌─────────────┐  ┌──────────────────┐  ┌───────────────┐  │
│  │  WebCrawler │  │ ContentExtractor │  │ OpenAIService │  │
│  └──────┬──────┘  └────────┬─────────┘  └───────┬───────┘  │
│         │                  │                     │          │
│  ┌──────▼──────────────────▼──────┐  ┌───────────▼───────┐  │
│  │       KnowledgeService         │  │    ChatService    │  │
│  └──────────────────┬─────────────┘  └───────────┬───────┘  │
└─────────────────────┼─────────────────────────────┼─────────┘
                      │                             │
┌─────────────────────▼─────────────────────────────▼─────────┐
│                    data/ (JSON files)                        │
│  users.json  sessions.json  websites.json  conversations.json│
└──────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────┐
│                    OpenAI API (external)                      │
│                    gpt-4o-mini / gpt-4o                      │
└──────────────────────────────────────────────────────────────┘
```

## Component Descriptions

### FastAPI Application (`app/main.py`)
- Serves HTML templates via Jinja2
- Hosts REST API under `/api/`
- Uses `SessionMiddleware` for cookie-based auth
- Mounts static files at `/static/`

### Route Modules

| Module | Prefix | Responsibility |
|--------|--------|---------------|
| `pages.py` | `/` | HTML template rendering |
| `auth.py` | `/api/auth` | User auth (signup/login/logout/me) |
| `website.py` | `/api/website` | URL crawl + analyze (SSE) |
| `chat.py` | `/api/chat` | AI chat with streaming (SSE) |
| `history.py` | `/api/history` | CRUD for websites and conversations |

### SSE Streaming

Two endpoints use Server-Sent Events for real-time updates:

**Analysis** (`GET /api/website/analyze?url=...`):
```
data: {"step": "Connecting to website", "percent": 10}
data: {"step": "Discovering pages", "percent": 30}
data: {"step": "Extracting content", "percent": 55}
data: {"step": "Cleaning information", "percent": 70}
data: {"step": "Building knowledge base", "percent": 85}
data: {"step": "AI ready", "percent": 100}
data: {"done": true, "website_id": "abc123", "pages": [...]}
```

**Chat** (`POST /api/chat`):
```
data: {"chunk": "The website "}
data: {"chunk": "is about..."}
data: {"done": true, "sources": [{"title": "About", "url": "/about"}]}
```

## Data Models

### User
```json
{
  "id": "uuid_hex",
  "email": "user@example.com",
  "name": "Full Name",
  "password_hash": "$2b$12$...",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Website
```json
{
  "id": "uuid_hex",
  "user_id": "uuid_hex",
  "url": "https://example.com",
  "domain": "example.com",
  "pages": [
    {
      "url": "https://example.com/about",
      "title": "About Us",
      "description": "...",
      "text": "clean extracted text...",
      "word_count": 450
    }
  ],
  "page_count": 1,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Conversation
```json
{
  "id": "uuid_hex",
  "user_id": "uuid_hex",
  "website_id": "uuid_hex",
  "website_url": "https://example.com",
  "name": "Chat about example.com",
  "messages": [
    {
      "role": "user",
      "content": "What is this website about?",
      "timestamp": "2024-01-01T00:00:00Z"
    },
    {
      "role": "assistant",
      "content": "This website is about...",
      "sources": [{"title": "Home", "url": "https://example.com"}],
      "timestamp": "2024-01-01T00:00:01Z"
    }
  ],
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:01Z"
}
```

### Session
```json
{
  "token": "random_hex_token",
  "user_id": "uuid_hex",
  "created_at": "2024-01-01T00:00:00Z",
  "expires_at": "2024-01-08T00:00:00Z"
}
```

## Security Model

- **Auth**: Cookie-based sessions. Session token stored in `sessions.json`, validated on every protected request.
- **Passwords**: bcrypt hashed via passlib. Never stored or logged in plaintext.
- **API Key**: `OPENAI_API_KEY` only on server, loaded from `.env`. Never sent to browser.
- **Crawling**: URL validated (http/https only), robots.txt checked, page limit enforced, request timeout enforced.
- **Content**: Size capped at `MAX_CONTENT_SIZE` bytes before sending to OpenAI.
