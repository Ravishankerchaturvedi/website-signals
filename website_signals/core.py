"""Fetch one public page and describe visible site capabilities without lead data."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen


SIGNAL_LABELS = {
    "title": "a document title",
    "description": "a meta description",
    "headings": "visible headings",
    "navigation": "navigation links",
    "contact_page": "a contact-page link",
    "about_page": "an about-page link",
    "pricing_page": "a pricing-page link",
    "blog_page": "a blog or news link",
    "social_links": "social profile links",
    "search": "a search control",
    "form": "an HTML form",
    "call_to_action": "a call-to-action link or button",
    "mobile_viewport": "a mobile viewport declaration",
    "open_graph": "Open Graph metadata",
    "structured_data": "JSON-LD structured data",
    "favicon": "a favicon link",
}


class _Page(HTMLParser):
    def __init__(self, page_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.page_url = page_url
        self.title = ""
        self.description = ""
        self.lang = ""
        self.headings: list[str] = []
        self.links: list[str] = []
        self.social_links: list[str] = []
        self._text: list[str] = []
        self._capture_title = False
        self._capture_heading = False
        self._heading_text: list[str] = []
        self.signals: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if tag == "nav":
            self.signals.add("navigation")
        if tag == "html" and data.get("lang"):
            self.lang = data["lang"] or ""
        if tag == "title":
            self._capture_title = True
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._capture_heading = True
            self._heading_text = []
        if tag == "meta":
            name = (data.get("name") or "").lower()
            prop = (data.get("property") or "").lower()
            content = (data.get("content") or "").strip()
            if name == "description" and content:
                self.description = content
                self.signals.add("description")
            if name == "viewport":
                self.signals.add("mobile_viewport")
            if prop.startswith("og:"):
                self.signals.add("open_graph")
        if tag == "script" and (data.get("type") or "").lower() == "application/ld+json":
            self.signals.add("structured_data")
        if tag == "form":
            self.signals.add("form")
        if tag == "input" and (data.get("type") or "").lower() == "search":
            self.signals.add("search")
        if tag == "link":
            rel = {part.lower() for part in (data.get("rel") or "").split()}
            href = data.get("href")
            if "icon" in rel:
                self.signals.add("favicon")
            if href:
                absolute = urljoin(self.page_url, href)
                self.links.append(absolute)
                self._classify_link(absolute, data.get("aria-label", ""))
        if tag == "a":
            href = data.get("href")
            if href:
                absolute = urljoin(self.page_url, href)
                self.links.append(absolute)
                self._classify_link(absolute, data.get("aria-label", ""))
        if tag == "button":
            self.signals.add("call_to_action")

    def _classify_link(self, href: str, label: str) -> None:
        parsed = urlparse(href)
        path = (parsed.path + " " + parsed.query + " " + label).lower()
        host = parsed.netloc.lower()
        if any(word in path for word in ("contact", "reach-us", "get-in-touch")):
            self.signals.add("contact_page")
        if any(word in path for word in ("about", "company", "who-we-are")):
            self.signals.add("about_page")
        if any(word in path for word in ("pricing", "plans", "packages")):
            self.signals.add("pricing_page")
        if any(word in path for word in ("blog", "news", "insights", "articles")):
            self.signals.add("blog_page")
        if any(domain in host for domain in ("facebook.", "instagram.", "linkedin.", "youtube.", "x.com", "twitter.", "tiktok.")):
            self.social_links.append(href)
            self.signals.add("social_links")
        if any(word in path for word in ("book", "demo", "start", "learn-more", "subscribe", "signup", "sign-up")):
            self.signals.add("call_to_action")

    def handle_data(self, data: str) -> None:
        text = " ".join(data.split())
        if not text:
            return
        self._text.append(text)
        if self._capture_title:
            self.title += text
        if self._capture_heading:
            self._heading_text.append(text)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._capture_title = False
            if self.title:
                self.signals.add("title")
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            heading = " ".join(self._heading_text).strip()
            if heading:
                self.headings.append(heading)
                self.signals.add("headings")
            self._capture_heading = False


def _normalise_url(value: str) -> str:
    value = value.strip()
    if not re.match(r"^https?://", value, re.I):
        value = "https://" + value
    return value


def inspect_site(url: str, *, timeout: float = 15.0, opener=urlopen) -> dict:
    """Return public HTML observations; no contact values or lead records are collected."""
    target = _normalise_url(url)
    request = Request(target, headers={"User-Agent": "website-signals/0.1 (public HTML observer)"})
    try:
        with opener(request, timeout=timeout) as response:
            final_url = response.geturl()
            content_type = response.headers.get_content_type()
            body = response.read(1_500_000)
        if content_type not in {"text/html", "application/xhtml+xml"}:
            return {"input": url, "url": final_url, "status": "not_html", "content_type": content_type}
        return inspect_html(body.decode("utf-8", errors="replace"), input_url=url, final_url=final_url)
    except Exception as exc:  # a CLI report should remain machine-readable
        return {"input": url, "url": target, "status": "unreachable", "error": type(exc).__name__}


def inspect_html(html: str, *, input_url: str = "local", final_url: str | None = None) -> dict:
    """Inspect supplied HTML, useful for offline fixtures and deterministic tests."""
    parser = _Page(final_url or input_url)
    parser.feed(html)
    try:
        present = sorted(parser.signals)
        missing = sorted(set(SIGNAL_LABELS) - parser.signals)
        return {
            "input": input_url,
            "url": final_url or input_url,
            "status": "ok",
            "observations": {
                "present": present,
                "missing": missing,
                "title": parser.title.strip(),
                "description_present": bool(parser.description),
                "heading_count": len(parser.headings),
                "navigation_link_count": len(parser.links),
                "social_link_count": len(set(parser.social_links)),
                "language": parser.lang,
            },
        }
    except Exception as exc:
        return {"input": input_url, "url": final_url or input_url, "status": "invalid_html", "error": type(exc).__name__}


def report_json(url: str) -> str:
    """Convenience wrapper used by the CLI and examples."""
    return json.dumps(inspect_site(url), indent=2, sort_keys=True)
