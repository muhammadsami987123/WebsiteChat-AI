# Contributing to WebsiteChat AI

Thank you for your interest in contributing!

## Development Setup

```bash
# 1. Fork and clone
git clone https://github.com/your-username/websitechat-ai.git
cd websitechat-ai

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env — add your OPENAI_API_KEY

# 5. Run dev server
uvicorn app.main:app --reload --port 8000
```

## Code Style

- **Python**: Follow PEP 8. Use type hints on all function signatures. Prefer `async/await` for I/O.
- **HTML/JS**: Tailwind CSS utility classes. Vanilla JS only — no frameworks.
- **Naming**: `snake_case` for Python, `camelCase` for JS, `kebab-case` for CSS classes.
- Keep functions focused and small. Document non-obvious logic with inline comments.

## Project Structure

See [ARCHITECTURE.md](ARCHITECTURE.md) for a full breakdown of where code lives and why.

## Making Changes

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make focused, well-scoped changes
3. Test manually: signup → login → analyze a URL → chat → check history
4. Ensure no secrets (`.env`, API keys) are committed
5. Open a pull request with a clear description of what changed and why

## Pull Request Guidelines

- Keep PRs focused — one feature or fix per PR
- Describe the problem and solution in the PR body
- Include manual testing steps
- Reference any related issues

## Reporting Issues

Open a GitHub issue with:
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
- Any relevant error messages or logs

## Code of Conduct

Be respectful, constructive, and collaborative. Harassment or discrimination of any kind is not tolerated.
