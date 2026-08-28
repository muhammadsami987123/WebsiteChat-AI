import asyncio
import json
import logging
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.routes.auth import get_current_user
from app.services.crawler import WebCrawler
from app.services.knowledge_service import KnowledgeService

logger = logging.getLogger(__name__)
router = APIRouter()
knowledge_service = KnowledgeService()


class AnalyzeRequest(BaseModel):
    url: str


async def _sse_event(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"


@router.get("/analyze")
async def analyze_website(url: str, request: Request):
    """
    Stream SSE progress events while crawling, then emit done event with results.
    """
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    url = url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    website_id = uuid.uuid4().hex

    async def event_stream() -> AsyncGenerator[str, None]:
        crawler = WebCrawler()
        progress_queue: asyncio.Queue = asyncio.Queue()

        async def progress_callback(step: str, percent: int):
            await progress_queue.put({"step": step, "percent": percent})

        async def run_crawl():
            try:
                pages = await crawler.crawl(url, progress_callback=progress_callback)
                await progress_queue.put({"__pages": pages})
            except Exception as e:
                await progress_queue.put({"__error": str(e)})

        crawl_task = asyncio.create_task(run_crawl())

        try:
            while True:
                try:
                    item = await asyncio.wait_for(progress_queue.get(), timeout=60.0)
                except asyncio.TimeoutError:
                    yield await _sse_event({"error": "Crawl timed out"})
                    crawl_task.cancel()
                    return

                if "__error" in item:
                    yield await _sse_event({"error": item["__error"]})
                    return

                if "__pages" in item:
                    pages = item["__pages"]
                    if not pages:
                        yield await _sse_event(
                            {"error": "No pages could be crawled from this URL"}
                        )
                        return

                    # Save to knowledge base
                    try:
                        record = knowledge_service.save_website(
                            website_id, user["id"], url, pages
                        )
                        page_list = [
                            {"url": p["url"], "title": p.get("title", p["url"])}
                            for p in record.get("pages", [])
                        ]
                        yield await _sse_event(
                            {
                                "done": True,
                                "website_id": website_id,
                                "pages": page_list,
                                "page_count": len(page_list),
                            }
                        )
                    except Exception as e:
                        logger.error(f"Failed to save website: {e}")
                        yield await _sse_event({"error": "Failed to save website data"})
                    return

                # Regular progress event
                yield await _sse_event(item)

        except asyncio.CancelledError:
            crawl_task.cancel()
            raise
        finally:
            if not crawl_task.done():
                crawl_task.cancel()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{website_id}")
async def get_website(website_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    website = knowledge_service.get_website(website_id)
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
    if website.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")

    # Return without full page text to keep response lean
    return {
        "id": website["id"],
        "url": website["url"],
        "page_count": website.get("page_count", 0),
        "created_at": website.get("created_at", ""),
    }


@router.get("/{website_id}/pages")
async def get_website_pages(website_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    website = knowledge_service.get_website(website_id)
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
    if website.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")

    pages = [
        {
            "url": p.get("url", ""),
            "title": p.get("title", ""),
            "word_count": p.get("word_count", 0),
            "description": p.get("description", ""),
        }
        for p in website.get("pages", [])
    ]
    return {"pages": pages, "total": len(pages)}


@router.delete("/{website_id}")
async def delete_website(website_id: str, request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    success = knowledge_service.delete_website(website_id, user["id"])
    if not success:
        raise HTTPException(
            status_code=404, detail="Website not found or access denied"
        )
    return {"message": "Website deleted successfully"}
