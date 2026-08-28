import json
import logging
import re
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.routes.auth import get_current_user
from app.services.chat_service import ChatService
from app.services.knowledge_service import KnowledgeService
from app.services.openai_service import stream_completion

logger = logging.getLogger(__name__)
router = APIRouter()
chat_service = ChatService()
knowledge_service = KnowledgeService()


class ChatRequest(BaseModel):
    website_id: str
    message: str
    conversation_id: str | None = None


def _extract_sources(text: str, website_id: str) -> list[dict]:
    """Extract [Title](URL) markdown link citations from AI response."""
    sources = []
    pattern = re.compile(r"\[([^\]]+)\]\((https?://[^\)]+)\)")
    seen_urls = set()
    for match in pattern.finditer(text):
        title, url = match.group(1), match.group(2)
        if url not in seen_urls:
            sources.append({"title": title, "url": url})
            seen_urls.add(url)
    return sources


async def _sse_event(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"


@router.post("")
async def chat(body: ChatRequest, request: Request):
    """Stream AI response via SSE."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    website_id = body.website_id.strip()
    message = body.message.strip()
    conversation_id = body.conversation_id

    if not website_id or not message:
        raise HTTPException(status_code=400, detail="website_id and message are required")

    # Validate website ownership
    website = knowledge_service.get_website(website_id)
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
    if website.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Create conversation if needed
    if not conversation_id:
        conversation_id = chat_service.create_conversation(
            user["id"], website_id, website["url"]
        )

    # Verify conversation belongs to user
    conv_meta = chat_service.get_conversation_meta(conversation_id)
    if conv_meta and conv_meta.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Save user message
    try:
        chat_service.save_message(conversation_id, "user", message)
    except Exception as e:
        logger.error(f"Failed to save user message: {e}")
        raise HTTPException(status_code=500, detail="Failed to save message")

    # Build history for AI (last 10 messages)
    history = chat_service.get_conversation(conversation_id)
    ai_messages = [
        {"role": m["role"], "content": m["content"]}
        for m in history[-10:]
        if m["role"] in ("user", "assistant")
    ]

    # Get website context
    context = knowledge_service.get_context_for_query(website_id, message)

    async def event_stream() -> AsyncGenerator[str, None]:
        full_response = []
        try:
            async for chunk in stream_completion(ai_messages, context):
                full_response.append(chunk)
                yield await _sse_event({"chunk": chunk})

            full_text = "".join(full_response)
            sources = _extract_sources(full_text, website_id)

            # Persist assistant message
            try:
                chat_service.save_message(
                    conversation_id, "assistant", full_text, sources
                )
            except Exception as e:
                logger.error(f"Failed to save assistant message: {e}")

            yield await _sse_event(
                {
                    "done": True,
                    "conversation_id": conversation_id,
                    "sources": sources,
                }
            )
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield await _sse_event({"error": str(e)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{conversation_id}")
async def get_chat_history(conversation_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    conv_meta = chat_service.get_conversation_meta(conversation_id)
    if not conv_meta:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if conv_meta.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")

    messages = chat_service.get_conversation(conversation_id)
    return {
        "conversation_id": conversation_id,
        "name": conv_meta.get("name", ""),
        "website_id": conv_meta.get("website_id", ""),
        "website_url": conv_meta.get("website_url", ""),
        "messages": messages,
    }


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    success = chat_service.delete_conversation(conversation_id, user["id"])
    if not success:
        raise HTTPException(
            status_code=404, detail="Conversation not found or access denied"
        )
    return {"message": "Conversation deleted successfully"}
