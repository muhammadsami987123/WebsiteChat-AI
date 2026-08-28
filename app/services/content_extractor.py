import re
from bs4 import BeautifulSoup, Comment


class ContentExtractor:
    # Tags to strip entirely (including their content)
    STRIP_TAGS = [
        "script", "style", "noscript", "iframe", "embed", "object",
        "head", "meta", "link", "svg", "canvas",
    ]
    # Tags to remove but keep their text content
    UNWANTED_STRUCTURAL = [
        "nav", "footer", "header", "aside", "advertisement",
        "banner", "cookie", "popup",
    ]

    def extract(self, html: str, url: str) -> dict:
        """
        Parse HTML and return structured content dict:
        {
            url, title, description, headings, paragraphs,
            links, text, word_count
        }
        """
        if not html:
            return self._empty(url)

        try:
            soup = BeautifulSoup(html, "lxml")
        except Exception:
            return self._empty(url)

        # Remove comment nodes
        for comment in soup.find_all(string=lambda t: isinstance(t, Comment)):
            comment.extract()

        # Strip unwanted tags entirely
        for tag_name in self.STRIP_TAGS:
            for tag in soup.find_all(tag_name):
                tag.decompose()

        # Remove structural nav/footer/header elements
        for tag_name in self.UNWANTED_STRUCTURAL:
            for tag in soup.find_all(tag_name):
                tag.decompose()
        # Also remove by common class/id patterns
        noise_patterns = re.compile(
            r"(nav|navbar|footer|header|sidebar|cookie|ad-|ads-|advertisement|banner|popup|modal|overlay)",
            re.IGNORECASE,
        )
        for tag in soup.find_all(True):
            tag_id = tag.get("id", "")
            tag_class = " ".join(tag.get("class", []))
            if noise_patterns.search(tag_id) or noise_patterns.search(tag_class):
                tag.decompose()

        # --- Title ---
        title = ""
        title_tag = soup.find("title")
        if title_tag:
            title = self.clean_text(title_tag.get_text())

        # --- Meta description ---
        description = ""
        meta_desc = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
        if meta_desc and meta_desc.get("content"):
            description = self.clean_text(meta_desc["content"])

        # --- Headings ---
        headings: list[str] = []
        for level in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            for h in soup.find_all(level):
                text = self.clean_text(h.get_text())
                if text:
                    headings.append(text)

        # --- Paragraphs (main content focus) ---
        paragraphs: list[str] = []
        # Try to find main content container first
        main_content = (
            soup.find("main")
            or soup.find("article")
            or soup.find(id=re.compile(r"(content|main|body)", re.I))
            or soup.find(class_=re.compile(r"(content|main|body|post|article)", re.I))
            or soup.body
        )
        if main_content:
            for p in main_content.find_all("p"):
                text = self.clean_text(p.get_text())
                if text and len(text) > 20:  # skip trivially short snippets
                    paragraphs.append(text)

        # --- Links ---
        links: list[dict] = []
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            link_text = self.clean_text(a.get_text())
            if href and not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                links.append({"text": link_text, "href": href})

        # --- Full clean text ---
        body = soup.body or soup
        raw_text = body.get_text(separator=" ")
        full_text = self.clean_text(raw_text)

        # Build combined text prioritising headings + paragraphs
        structured_text_parts = []
        if title:
            structured_text_parts.append(f"Title: {title}")
        if description:
            structured_text_parts.append(f"Description: {description}")
        for h in headings:
            structured_text_parts.append(h)
        for p in paragraphs:
            structured_text_parts.append(p)
        # Fallback to full body text if paragraphs are sparse
        if len(paragraphs) < 3:
            structured_text_parts.append(full_text)

        combined_text = "\n".join(structured_text_parts)
        word_count = len(combined_text.split())

        return {
            "url": url,
            "title": title,
            "description": description,
            "headings": headings,
            "paragraphs": paragraphs,
            "links": links[:50],  # cap to avoid bloat
            "text": combined_text,
            "word_count": word_count,
        }

    def clean_text(self, text: str) -> str:
        """Remove extra whitespace and normalise."""
        if not text:
            return ""
        # Replace various whitespace chars with a single space
        text = re.sub(r"[\r\n\t\f\v]+", " ", text)
        text = re.sub(r" {2,}", " ", text)
        return text.strip()

    def _empty(self, url: str) -> dict:
        return {
            "url": url,
            "title": "",
            "description": "",
            "headings": [],
            "paragraphs": [],
            "links": [],
            "text": "",
            "word_count": 0,
        }
