import json
import logging
import uuid
from datetime import datetime

from app.config import settings

logger = logging.getLogger(__name__)


def _read_json(filepath: str) -> list:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_json(filepath: str, data) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class ChatService:
    # ------------------------------------------------------------------ #
    # Conversation lifecycle                                               #
    # ------------------------------------------------------------------ #

    def create_conversation(
        self, user_id: str, website_id: str, website_url: str
    ) -> str:
        """Create a new conversation record and return its ID."""
        conversation_id = uuid.uuid4().hex
        record = {
            "id": conversation_id,
            "user_id": user_id,
            "website_id": website_id,
            "website_url": website_url,
            "name": f"Chat about {website_url}",
            "messages": [],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        conversations.append(record)
        try:
            _write_json(settings.CONVERSATIONS_FILE, conversations)
        except Exception as e:
            logger.error(f"Failed to create conversation: {e}")
            raise
        return conversation_id

    def delete_conversation(self, conversation_id: str, user_id: str) -> bool:
        """Delete a conversation belonging to the user."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        original_len = len(conversations)
        conversations = [
            c
            for c in conversations
            if not (c["id"] == conversation_id and c.get("user_id") == user_id)
        ]
        if len(conversations) == original_len:
            return False
        try:
            _write_json(settings.CONVERSATIONS_FILE, conversations)
            return True
        except Exception as e:
            logger.error(f"Failed to delete conversation {conversation_id}: {e}")
            return False

    def rename_conversation(
        self, conversation_id: str, user_id: str, name: str
    ) -> bool:
        """Rename a conversation. Returns True on success."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        updated = False
        for c in conversations:
            if c["id"] == conversation_id and c.get("user_id") == user_id:
                c["name"] = name.strip()
                c["updated_at"] = datetime.utcnow().isoformat()
                updated = True
                break
        if not updated:
            return False
        try:
            _write_json(settings.CONVERSATIONS_FILE, conversations)
            return True
        except Exception as e:
            logger.error(f"Failed to rename conversation {conversation_id}: {e}")
            return False

    # ------------------------------------------------------------------ #
    # Messages                                                             #
    # ------------------------------------------------------------------ #

    def save_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        sources: list | None = None,
    ) -> None:
        """Append a message to the conversation."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        message = {
            "id": uuid.uuid4().hex,
            "role": role,
            "content": content,
            "sources": sources or [],
            "created_at": datetime.utcnow().isoformat(),
        }
        found = False
        for c in conversations:
            if c["id"] == conversation_id:
                c.setdefault("messages", []).append(message)
                c["updated_at"] = datetime.utcnow().isoformat()
                found = True
                break
        if not found:
            logger.warning(f"Conversation {conversation_id} not found for message save")
            return
        try:
            _write_json(settings.CONVERSATIONS_FILE, conversations)
        except Exception as e:
            logger.error(f"Failed to save message to {conversation_id}: {e}")
            raise

    def get_conversation(self, conversation_id: str) -> list[dict]:
        """Return the messages list for a conversation."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        for c in conversations:
            if c["id"] == conversation_id:
                return c.get("messages", [])
        return []

    def get_conversation_meta(self, conversation_id: str) -> dict | None:
        """Return full conversation record (without messages for listing)."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        for c in conversations:
            if c["id"] == conversation_id:
                return c
        return None

    def get_user_conversations(self, user_id: str) -> list[dict]:
        """Return conversation summaries (no messages) for a user."""
        conversations = _read_json(settings.CONVERSATIONS_FILE)
        result = []
        for c in conversations:
            if c.get("user_id") == user_id:
                result.append(
                    {
                        "id": c["id"],
                        "name": c.get("name", ""),
                        "website_id": c.get("website_id", ""),
                        "website_url": c.get("website_url", ""),
                        "created_at": c.get("created_at", ""),
                        "updated_at": c.get("updated_at", ""),
                        "message_count": len(c.get("messages", [])),
                    }
                )
        # newest first
        result.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return result
