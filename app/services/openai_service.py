import logging
from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = """You are a helpful AI assistant for WebsiteChat AI. You help users understand websites by answering questions based on their extracted content.

You have been given the extracted content from a website. Your job is to answer questions about this website.

Rules:
- For questions about the website's content, services, pages, or information: answer based on the provided website content and cite sources using [Page Title](URL) format
- For general conversational messages (greetings like "hi", "hello", simple acknowledgements): respond naturally and briefly, then offer to help with the website
- If specific information is genuinely not found in the website content: say "I couldn't find that specific information on this website" and suggest what you can help with
- Be helpful, friendly, concise, and accurate
- Format responses with markdown when appropriate
- Never make up information that isn't in the website content"""


def _build_messages(messages: list[dict], context: str) -> list[dict]:
    """Inject website context into the message list as a system + context message."""
    system_with_context = (
        f"{SYSTEM_PROMPT}\n\n"
        f"## Website Content\n\n{context}"
    )
    return [{"role": "system", "content": system_with_context}] + messages


async def get_completion(messages: list[dict], context: str) -> str:
    """Return a full AI response string with website context injected."""
    try:
        full_messages = _build_messages(messages, context)
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=full_messages,
            temperature=0.3,
            max_tokens=1500,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        logger.error(f"OpenAI completion error: {e}")
        raise


async def stream_completion(
    messages: list[dict], context: str
) -> AsyncGenerator[str, None]:
    """Stream AI response — yields text chunks."""
    try:
        full_messages = _build_messages(messages, context)
        stream = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=full_messages,
            temperature=0.3,
            max_tokens=1500,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content
    except Exception as e:
        logger.error(f"OpenAI streaming error: {e}")
        raise
