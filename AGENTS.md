# AGENTS.md — WebsiteChat AI

## Purpose

This file guides AI agents (Claude Code, Codex, etc.) working in this codebase.

## Project Purpose

WebsiteChat AI crawls public websites and enables conversational AI chat grounded in the extracted content. The AI must answer ONLY based on crawled content — it must not hallucinate or invent information not found on the website.

## Service Roles

### crawler.py — WebCrawler
- Accepts a URL, validates it, respects robots.txt
- Async BFS crawl limited to `MAX_PAGES` pages on the same domain
- Returns list of `{url, html, title}` dicts
- Reports progress via callback for SSE streaming

### content_extractor.py — ContentExtractor
- Takes raw HTML, strips scripts/styles/nav/footer
- Returns structured: `{url, title, description, headings, paragraphs, text, word_count}`
- Focus on main content — avoid boilerplate

### knowledge_service.py — KnowledgeService
- Persists crawled + extracted data to `data/websites.json`
- Builds context strings for OpenAI (formatted page content, limited to MAX_CONTENT_SIZE)
- Source attribution: keeps content grouped by page URL

### openai_service.py
- Wraps AsyncOpenAI client
- Injects website context into system prompt
- Streams responses via async generator
- Model configurable via OPENAI_MODEL env var

### chat_service.py — ChatService
- Manages conversation records in `data/conversations.json`
- Stores message history per conversation
- Supports rename/delete operations

## Data Flow

```
User enters URL
    → POST /api/website/analyze (SSE)
    → WebCrawler.crawl(url) — fetches pages
    → ContentExtractor.extract(html) — per page
    → KnowledgeService.save_website(...) → websites.json
    → SSE: {"done": true, "website_id": "..."}

User sends chat message
    → POST /api/chat (SSE)
    → KnowledgeService.get_context_for_query(website_id, query)
    → openai_service.stream_completion(messages, context)
    → SSE: {"chunk": "..."} × N, then {"done": true, "sources": [...]}
```

## Security Constraints — ALWAYS Maintain

1. Never include OPENAI_API_KEY in any template or static file
2. Validate all URLs before crawling (must be http/https, valid domain)
3. Respect robots.txt — check before crawling each page
4. Enforce MAX_PAGES (default 20) — never crawl unlimited pages
5. Enforce MAX_CONTENT_SIZE — truncate content before sending to OpenAI
6. Hash passwords with bcrypt — never store plaintext
7. Validate session tokens on every protected route
8. Sanitize all user input before processing

## When Modifying Services

- `crawler.py`: Test with various site structures (SPAs, redirects, robots.txt blocks)
- `content_extractor.py`: Test with news sites, docs sites, e-commerce — content varies widely
- `openai_service.py`: Keep system prompt strict about answering only from context
- Auth routes: Always re-verify session on protected endpoints, never trust client-side state
