# WebsiteChat AI

Build a professional, UI-first AI web application called **WebsiteChat AI**.

## Core Concept

The user enters any public website URL.

Example:

```text
https://example.com
```

The system analyzes/crawls the accessible website content and creates a conversational knowledge base.

The user can then ask:

> What is this website about?

> What services does it provide?

> Summarize the main pages.

> Find information about pricing.

> Where can I contact them?

The AI should answer using the website's extracted content and show relevant source/page references whenever possible.

---

## Tech Stack

### Backend

* Python
* FastAPI
* OpenAI API
* Local JSON storage

### Frontend

* HTML5
* Tailwind CSS
* Vanilla JavaScript
* FastAPI HTML routing

Do NOT use React, Next.js, Vue, or an external database.

---

## Required Files

Create:

```text
CLAUDE.md
AGENTS.md
README.md
ARCHITECTURE.md
SECURITY.md
CONTRIBUTING.md
LICENSE
.env.example
.gitignore
```

Use MIT License.

---

## Pages

```text
/
 /about
 /how-it-works
 /contact
 /login
 /signup
 /dashboard
 /workspace
 /history
 /settings
```

Protect workspace, dashboard, history, and settings behind authentication.

---

## Homepage

Create a premium AI SaaS landing page.

Hero headline:

> Chat With Any Website.

Subheading:

> Enter a website URL, let AI understand its content, and start a conversation with the website.

Hero interface:

```text
[ https://example.com                         ]

                    [ Analyze Website ]
```

Include:

* Navbar
* Hero
* Feature section
* How it works
* Example conversation
* Use cases
* CTA
* Footer

Make the homepage visually impressive and responsive.

---

## Authentication

Create functional:

* Signup
* Login
* Logout
* Protected routes
* Session handling

Store users locally in:

```text
data/users.json
```

Add UI-only OAuth buttons:

```text
Continue with Google
Continue with GitHub
Continue with Apple
```

---

## Dashboard

Create a polished SaaS dashboard.

Sidebar:

```text
WebsiteChat AI

Dashboard
New Website
History
Saved
Settings
Logout
```

Dashboard should show:

* Websites analyzed
* Conversations
* Recent websites
* New Website button

---

## WEBSITE WORKSPACE

The main application interface should feel like a professional AI research/chat workspace.

Top section:

```text
Website URL
[ https://example.com ]

[ Analyze ]
```

After analysis show:

```text
Website
Status: Ready

Pages Found
Content Extracted
Last Updated
```

---

## ANALYSIS LOADER

Do not use a simple spinner.

Create an animated progress workflow:

```text
Connecting to website
        ↓
Discovering pages
        ↓
Extracting content
        ↓
Cleaning information
        ↓
Building knowledge base
        ↓
AI ready
```

Show progress:

```text
0% ─────────────────── 100%
```

Include live status text.

---

## CHAT INTERFACE

After analysis, display a modern ChatGPT-style workspace.

Layout:

```text
┌──────────────────────┬─────────────────────────┐
│ Website              │                         │
│ Pages                │        AI Chat          │
│ Sources              │                         │
│                      │                         │
│ /about               │ User question           │
│ /pricing             │ AI response             │
│ /contact             │                         │
│ /products            │                         │
└──────────────────────┴─────────────────────────┘
```

Chat features:

* Streaming-style responses
* Markdown rendering
* Copy response
* Regenerate
* Clear conversation
* Suggested questions
* Source references
* Conversation history

---

## WEBSITE SOURCES

Create a source explorer.

Show:

```text
Pages
URLs
Page titles
Extracted content
```

When the AI uses information from a page, display a source reference such as:

```text
Sources
[1] About
[2] Pricing
```

Clicking a source should reveal the relevant page/content.

---

## AI BEHAVIOR

Use OpenAI API through FastAPI.

The AI must answer based primarily on the analyzed website content.

If information cannot be found in the website knowledge base, clearly say that it could not be found instead of inventing information.

Keep website content separated by URL/page so source attribution remains possible.

---

## HISTORY

Save analyzed websites and conversations locally:

```text
data/
  users.json
  websites.json
  conversations.json
  sessions.json
```

History actions:

```text
Open
Rename
Delete
Continue Chat
```

---

## UI REQUIREMENTS

UI is the highest priority.

Design it as a premium modern AI SaaS application.

Use:

* Tailwind CSS
* responsive layout
* beautiful typography
* subtle gradients
* glass effects where appropriate
* polished cards
* professional chat interface
* source explorer
* smooth transitions
* skeleton states
* empty states
* error states
* mobile responsive navigation

Avoid generic dashboard templates and unnecessary visual clutter.

---

## Backend Structure

```text
app/
  main.py
  config.py

  routes/
    pages.py
    auth.py
    website.py
    chat.py
    history.py

  services/
    crawler.py
    content_extractor.py
    openai_service.py
    knowledge_service.py
    chat_service.py

  templates/
    index.html
    about.html
    how-it-works.html
    contact.html
    login.html
    signup.html
    dashboard.html
    workspace.html
    history.html
    settings.html

  static/
    css/
    js/

data/
  users.json
  websites.json
  conversations.json
  sessions.json
```

---

## Security

Implement:

* Password hashing
* Session protection
* URL validation
* Request timeouts
* Crawl limits
* Content size limits
* Safe HTML/content processing
* API key protection
* Input validation

Do not expose the OpenAI API key to the browser.

Respect robots.txt and reasonable crawling limits.

---

## Final Requirement

Build this as a complete working application, not a static mockup.

Priority:

1. Exceptional UI
2. Functional authentication
3. URL analysis
4. Website content extraction
5. AI chat
6. Source references
7. Conversation history
8. Responsive design
9. Error handling
10. Clean architecture

After implementation, run the application, test the complete URL → analysis → chat workflow, fix errors, and ensure the final product is polished enough for a professional portfolio demo.
