import json
import logging
import os
import uuid
from datetime import datetime

from app.config import settings
from app.services.content_extractor import ContentExtractor

logger = logging.getLogger(__name__)
extractor = ContentExtractor()


def _read_json(filepath: str) -> list:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_json(filepath: str, data) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class KnowledgeService:
    def save_website(
        self, website_id: str, user_id: str, url: str, pages: list[dict]
    ) -> dict:
        """Extract content from crawled pages and persist to websites.json."""
        extracted_pages = []
        for page in pages:
            try:
                content = extractor.extract(page.get("html", ""), page["url"])
                content["title"] = content["title"] or page.get("title", page["url"])
                # Drop raw html from storage
                extracted_pages.append(content)
            except Exception as e:
                logger.warning(f"Failed to extract content from {page['url']}: {e}")

        record = {
            "id": website_id,
            "user_id": user_id,
            "url": url,
            "pages": extracted_pages,
            "page_count": len(extracted_pages),
            "created_at": datetime.utcnow().isoformat(),
        }

        websites = _read_json(settings.WEBSITES_FILE)
        # Replace if already exists
        websites = [w for w in websites if w["id"] != website_id]
        websites.append(record)
        try:
            _write_json(settings.WEBSITES_FILE, websites)
        except Exception as e:
            logger.error(f"Failed to save website {website_id}: {e}")
            raise

        return record

    def get_website(self, website_id: str) -> dict | None:
        """Return a single website record or None."""
        websites = _read_json(settings.WEBSITES_FILE)
        for w in websites:
            if w["id"] == website_id:
                return w
        return None

    def get_user_websites(self, user_id: str) -> list[dict]:
        """Return all websites belonging to a user (without full page text)."""
        websites = _read_json(settings.WEBSITES_FILE)
        result = []
        for w in websites:
            if w.get("user_id") == user_id:
                # Return summary — omit bulky page text
                summary = {
                    "id": w["id"],
                    "url": w["url"],
                    "page_count": w.get("page_count", 0),
                    "created_at": w.get("created_at", ""),
                }
                result.append(summary)
        return result

    def delete_website(self, website_id: str, user_id: str) -> bool:
        """Delete a website if it belongs to the user. Returns True on success."""
        websites = _read_json(settings.WEBSITES_FILE)
        original_len = len(websites)
        websites = [
            w
            for w in websites
            if not (w["id"] == website_id and w.get("user_id") == user_id)
        ]
        if len(websites) == original_len:
            return False
        try:
            _write_json(settings.WEBSITES_FILE, websites)
            return True
        except Exception as e:
            logger.error(f"Failed to delete website {website_id}: {e}")
            return False

    def get_context_for_query(self, website_id: str, query: str) -> str:
        """
        Build a context string from the website's pages for the AI.
        Format per page: "Page: {title} ({url})\n{text}\n\n---\n"
        Respects MAX_CONTENT_SIZE limit.
        """
        website = self.get_website(website_id)
        if not website:
            return ""

        pages = website.get("pages", [])
        if not pages:
            return ""

        context_parts: list[str] = []
        total_chars = 0

        for page in pages:
            title = page.get("title") or page.get("url", "")
            page_url = page.get("url", "")
            text = page.get("text", "")

            if not text:
                continue

            entry = f"Page: {title} ({page_url})\n{text}\n\n---\n"

            if total_chars + len(entry) > settings.MAX_CONTENT_SIZE:
                # Try to fit a truncated version
                remaining = settings.MAX_CONTENT_SIZE - total_chars
                if remaining > 200:
                    entry = entry[:remaining]
                    context_parts.append(entry)
                break

            context_parts.append(entry)
            total_chars += len(entry)

        return "\n".join(context_parts)
