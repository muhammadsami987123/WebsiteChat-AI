# SECURITY.md — WebsiteChat AI

## Overview

This document describes the security measures implemented in WebsiteChat AI and known limitations.

## Implemented Security Controls

### Authentication & Session Management
- Passwords are hashed with **bcrypt** (via passlib) before storage — plaintext passwords are never stored or logged
- Sessions use random hex tokens stored in `data/sessions.json`
- Session tokens expire after 7 days
- Protected routes validate session on every request — no client-side trust
- Logout invalidates the server-side session token

### API Key Protection
- `OPENAI_API_KEY` is loaded from `.env` on the server only
- The API key is never included in HTML templates, static files, or API responses
- All OpenAI API calls are made server-side through FastAPI endpoints

### URL Validation & Crawling Safety
- URLs are validated for correct format and `http/https` scheme before crawling
- **robots.txt** is fetched and respected — pages disallowed by robots.txt are skipped
- Maximum pages per crawl: `MAX_PAGES` (default: 20) — prevents runaway crawls
- Request timeout: `REQUEST_TIMEOUT` (default: 15s) — prevents hanging on slow sites
- Total crawl timeout: `CRAWL_TIMEOUT` (default: 30s)
- Only same-domain links are followed — no cross-domain crawling

### Content Size Limits
- Extracted content is capped at `MAX_CONTENT_SIZE` bytes (default: 500KB) before being sent to OpenAI
- This prevents both excessive API costs and potential prompt injection via large content

### Input Validation
- All API inputs validated with Pydantic models via FastAPI
- Email format validated on signup
- URL format validated before crawling

### Safe Content Processing
- HTML is parsed with BeautifulSoup — raw HTML is never executed or reflected to users
- Script and style tags are stripped before content extraction
- Markdown in AI responses is rendered client-side with marked.js (XSS-safe configuration)

## Known Limitations

1. **Local JSON storage** — not suitable for production at scale. Concurrent writes may cause race conditions under high load. Use a proper database for production.

2. **No rate limiting** — the API endpoints do not currently implement rate limiting. Add middleware (e.g., slowapi) for production use.

3. **No CSRF protection** — the session cookie does not use CSRF tokens. For production, add CSRF middleware.

4. **HTTP only** — the dev server runs HTTP. For production, deploy behind HTTPS (nginx/caddy with TLS).

5. **OAuth buttons are UI-only** — the Google/GitHub/Apple OAuth buttons do not implement real OAuth flows. Do not present these as functional to end users.

6. **No email verification** — user signup does not verify email ownership.

## Responsible Disclosure

If you discover a security vulnerability, please report it by opening an issue on the project repository with the label `security`. Do not publicly disclose vulnerabilities before they are addressed.

## Production Deployment Checklist

- [ ] Set a strong random `SECRET_KEY` (32+ random bytes)
- [ ] Use HTTPS with a valid TLS certificate
- [ ] Replace JSON storage with PostgreSQL or similar
- [ ] Add rate limiting on auth and crawl endpoints
- [ ] Add CSRF protection
- [ ] Set `httponly=True` and `secure=True` on session cookies
- [ ] Configure appropriate CORS origins (not `*`)
- [ ] Enable logging and monitoring
- [ ] Review and tighten robots.txt crawl policies
