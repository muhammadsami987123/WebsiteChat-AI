import asyncio
import time
import logging
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
import validators
from bs4 import BeautifulSoup

from app.config import settings

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; WebsiteChatAI/1.0; +https://websitechat.ai)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


class WebCrawler:
    def __init__(self):
        self.visited: set[str] = set()
        self.pages: list[dict] = []
        self.base_domain: str = ""

    async def validate_url(self, url: str) -> bool:
        """Validate URL format and scheme."""
        if not url:
            return False
        if not url.startswith(("http://", "https://")):
            return False
        try:
            result = validators.url(url)
            return bool(result)
        except Exception:
            return False

    async def check_robots_txt(self, base_url: str) -> RobotFileParser:
        """Fetch and parse robots.txt; returns a RobotFileParser instance."""
        rp = RobotFileParser()
        robots_url = f"{base_url.rstrip('/')}/robots.txt"
        try:
            async with httpx.AsyncClient(
                timeout=settings.REQUEST_TIMEOUT, follow_redirects=True
            ) as client:
                resp = await client.get(robots_url, headers=HEADERS)
                if resp.status_code == 200:
                    rp.parse(resp.text.splitlines())
        except Exception:
            pass  # If robots.txt is unreachable, assume all allowed
        return rp

    async def fetch_page(self, client: httpx.AsyncClient, url: str) -> dict:
        """Fetch a single page. Returns {url, html, status_code}."""
        try:
            resp = await client.get(url, headers=HEADERS, follow_redirects=True)
            content_type = resp.headers.get("content-type", "")
            if "text/html" not in content_type:
                return {"url": url, "html": "", "status_code": resp.status_code}
            return {
                "url": str(resp.url),
                "html": resp.text,
                "status_code": resp.status_code,
            }
        except httpx.TimeoutException:
            logger.warning(f"Timeout fetching {url}")
            return {"url": url, "html": "", "status_code": 0}
        except Exception as e:
            logger.warning(f"Error fetching {url}: {e}")
            return {"url": url, "html": "", "status_code": 0}

    async def extract_links(self, html: str, base_url: str) -> list[str]:
        """Extract same-domain links from page HTML."""
        if not html:
            return []
        links: list[str] = []
        try:
            soup = BeautifulSoup(html, "lxml")
            base_parsed = urlparse(base_url)
            base_domain = base_parsed.netloc

            for tag in soup.find_all("a", href=True):
                href = tag["href"].strip()
                # Skip anchors, mailto, tel, javascript
                if href.startswith(("#", "mailto:", "tel:", "javascript:")):
                    continue
                full_url = urljoin(base_url, href)
                parsed = urlparse(full_url)
                # Normalise — strip fragment and query for dedup
                clean = parsed._replace(fragment="", query="").geturl()
                clean = clean.rstrip("/")
                if parsed.netloc == base_domain and clean not in self.visited:
                    links.append(clean)
        except Exception as e:
            logger.warning(f"Error extracting links from {base_url}: {e}")
        return links

    async def crawl(self, url: str, progress_callback=None) -> list[dict]:
        """
        Main crawl entry point. Returns list of {url, html, title} dicts.
        Respects MAX_PAGES and CRAWL_TIMEOUT settings.
        Calls progress_callback(step: str, percent: int) during crawl.
        """

        async def _progress(step: str, percent: int):
            if progress_callback:
                try:
                    await progress_callback(step, percent)
                except Exception:
                    pass

        self.visited.clear()
        self.pages.clear()

        # --- Step 1: Validate ---
        if not await self.validate_url(url):
            raise ValueError(f"Invalid URL: {url}")

        parsed = urlparse(url)
        self.base_domain = parsed.netloc
        origin = f"{parsed.scheme}://{parsed.netloc}"

        await _progress("Connecting to website", 10)

        # --- Step 2: robots.txt ---
        rp = await self.check_robots_txt(origin)

        def is_allowed(u: str) -> bool:
            try:
                return rp.can_fetch("*", u)
            except Exception:
                return True

        await _progress("Discovering pages", 30)

        start_time = time.monotonic()
        timeout = settings.CRAWL_TIMEOUT

        queue: list[str] = [url.rstrip("/")]
        self.visited.add(url.rstrip("/"))

        async with httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT,
            follow_redirects=True,
            limits=httpx.Limits(max_connections=5, max_keepalive_connections=5),
        ) as client:
            while queue and len(self.pages) < settings.MAX_PAGES:
                # Check overall crawl timeout
                if time.monotonic() - start_time > timeout:
                    logger.info("Crawl timeout reached")
                    break

                # Process up to 3 URLs concurrently
                batch = queue[:3]
                queue = queue[3:]

                # Filter by robots.txt
                batch = [u for u in batch if is_allowed(u)]
                if not batch:
                    continue

                tasks = [self.fetch_page(client, u) for u in batch]
                results = await asyncio.gather(*tasks, return_exceptions=True)

                for result in results:
                    if isinstance(result, Exception):
                        continue
                    if not result.get("html"):
                        continue
                    if result["status_code"] not in range(200, 300):
                        continue

                    page_url = result["url"]
                    html = result["html"]

                    # Extract title
                    title = page_url
                    try:
                        soup = BeautifulSoup(html, "lxml")
                        title_tag = soup.find("title")
                        if title_tag and title_tag.get_text(strip=True):
                            title = title_tag.get_text(strip=True)
                    except Exception:
                        pass

                    self.pages.append({"url": page_url, "html": html, "title": title})

                    if len(self.pages) >= settings.MAX_PAGES:
                        break

                    # Discover more links
                    new_links = await self.extract_links(html, page_url)
                    for link in new_links:
                        if link not in self.visited and len(queue) < settings.MAX_PAGES * 3:
                            self.visited.add(link)
                            queue.append(link)

                await _progress("Extracting content", 50)

        await _progress("Cleaning information", 70)
        await asyncio.sleep(0)  # yield to event loop

        await _progress("Building knowledge base", 85)
        await asyncio.sleep(0)

        await _progress("AI ready", 100)

        logger.info(f"Crawled {len(self.pages)} pages from {url}")
        return self.pages
