import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.routes.auth import get_current_user
from app.services.chat_service import ChatService
from app.services.knowledge_service import KnowledgeService

logger = logging.getLogger(__name__)
router = APIRouter()
chat_service = ChatService()
knowledge_service = KnowledgeService()


class RenameRequest(BaseModel):
    name: str


@router.get("")
async def get_history(request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    websites = knowledge_service.get_user_websites(user["id"])
    conversations = chat_service.get_user_conversations(user["id"])

    return {
        "websites": websites,
        "conversations": conversations,
    }


@router.delete("/website/{website_id}")
async def delete_website_history(website_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    success = knowledge_service.delete_website(website_id, user["id"])
    if not success:
        raise HTTPException(
            status_code=404, detail="Website not found or access denied"
        )
    return {"message": "Website deleted successfully"}


@router.delete("/conversation/{conversation_id}")
async def delete_conversation_history(conversation_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    success = chat_service.delete_conversation(conversation_id, user["id"])
    if not success:
        raise HTTPException(
            status_code=404, detail="Conversation not found or access denied"
        )
    return {"message": "Conversation deleted successfully"}


@router.patch("/conversation/{conversation_id}")
async def rename_conversation_history(
    conversation_id: str, body: RenameRequest, request: Request
):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name cannot be empty")

    success = chat_service.rename_conversation(conversation_id, user["id"], name)
    if not success:
        raise HTTPException(
            status_code=404, detail="Conversation not found or access denied"
        )
    return {"message": "Conversation renamed successfully"}
