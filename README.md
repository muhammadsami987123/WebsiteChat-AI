# WebsiteChat AI

**Chat with any website using AI.**

Enter a URL → AI crawls and understands the content → Ask anything about it.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green) ![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange) ![Tailwind](https://img.shields.io/badge/Tailwind-CSS-38bdf8) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **AI-Powered Analysis** — Crawls any public website and builds a knowledge base
- **Conversational Chat** — Ask questions, get answers grounded in the website's content
- **Source References** — Every AI response cites the exact pages it used
- **Multi-Page Crawling** — Follows internal links up to a configurable page limit
- **Streaming Responses** — Real-time AI output via Server-Sent Events
- **Animated Progress** — Step-by-step analysis loader (not just a spinner)
- **Conversation History** — All chats saved and resumable
- **User Authentication** — Signup, login, protected routes, session management
- **Premium UI** — Dark theme, glassmorphism, fully responsive

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, FastAPI, Uvicorn |
| AI | OpenAI API (gpt-4o-mini default) |
| Crawling | httpx, BeautifulSoup4 |
| Frontend | HTML5, Tailwind CSS, Vanilla JS |
| Templating | Jinja2 |
| Storage | Local JSON files |
| Auth | bcrypt (passlib), cookie sessions |

## Installation

**Prerequisites**: Python 3.10+, an OpenAI API key

```bash
# 1. Clone the repository
git clone https://github.com/your-username/websitechat-ai.git
cd websitechat-ai

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
```

Edit `.env` and set your `OPENAI_API_KEY`:
```env
OPENAI_API_KEY=sk-your-key-here
SECRET_KEY=your-random-secret-key
```

```bash
# 5. Run the application
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000** in your browser.

## Usage

1. **Sign up** at `/signup` and log in
2. Go to the **Workspace** (`/workspace`)
3. Enter any public URL (e.g. `https://stripe.com`)
4. Watch the animated analysis progress
5. Ask questions in the chat — sources are cited automatically
6. View your history at `/history`

## Project Structure

```
websitechat-ai/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Settings from .env
│   ├── routes/
│   │   ├── pages.py         # HTML page routes
│   │   ├── auth.py          # Auth API
│   │   ├── website.py       # Crawl/analyze API (SSE)
│   │   ├── chat.py          # Chat API (SSE streaming)
│   │   └── history.py       # History CRUD
│   ├── services/
│   │   ├── crawler.py       # Async web crawler
│   │   ├── content_extractor.py  # HTML → clean text
│   │   ├── openai_service.py     # OpenAI wrapper
│   │   ├── knowledge_service.py  # Website data storage
│   │   └── chat_service.py       # Conversation storage
│   ├── templates/           # Jinja2 HTML templates
│   └── static/              # CSS + JS assets
├── data/                    # JSON storage (gitignored)
├── requirements.txt
├── .env.example
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Create account |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/me` | Current user |
| GET | `/api/website/analyze?url=` | Crawl URL (SSE) |
| GET | `/api/website/{id}` | Get website data |
| DELETE | `/api/website/{id}` | Delete website |
| POST | `/api/chat` | Chat with AI (SSE) |
| GET | `/api/chat/{id}` | Get conversation |
| GET | `/api/history` | User history |

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | Required. Your OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model to use |
| `SECRET_KEY` | — | Required. Session signing key |
| `MAX_PAGES` | `20` | Max pages to crawl per site |
| `MAX_CONTENT_SIZE` | `500000` | Max content bytes sent to AI |
| `CRAWL_TIMEOUT` | `30` | Total crawl timeout (seconds) |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and PR guidelines.

## Security

See [SECURITY.md](SECURITY.md) for the security model and production deployment checklist.

## License

MIT — see [LICENSE](LICENSE)
