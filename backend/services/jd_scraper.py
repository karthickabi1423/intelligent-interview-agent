"""
JD Scraper Service — Extracts job description text from a URL or accepts manual paste.

Flow:
    if URL provided → scrape with httpx + BeautifulSoup
    else            → use pasted text directly
"""

import logging
import re

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Common user-agent to avoid bot-detection blocks
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


async def get_jd_text(jd_url: str = None, jd_text: str = None) -> tuple[str, str]:
    """
    Retrieve job description text either by scraping a URL or using pasted text.

    Args:
        jd_url:  Optional URL to scrape.
        jd_text: Optional manually pasted JD text.

    Returns:
        Tuple of (jd_text: str, source: str).
        source is the URL or "manual".

    Raises:
        ValueError: If neither jd_url nor jd_text is provided.
    """
    # ── Validate jd_url is actually a URL ─────────────────────────────────────
    # Guard against users accidentally pasting JD text into the URL field.
    # If jd_url doesn't start with http:// or https://, fall through to plain text.
    if jd_url and jd_url.strip():
        url_candidate = jd_url.strip()
        if url_candidate.startswith(("http://", "https://")):
            logger.info("[JD Scraper] Scraping URL: %s", url_candidate)
            text = await scrape_url(url_candidate)
            return text, url_candidate
        else:
            # Looks like plain text was pasted into the URL field — use it directly
            logger.warning(
                "[JD Scraper] jd_url does not look like a URL (no http/https). "
                "Treating it as plain JD text instead. First 80 chars: %s",
                url_candidate[:80],
            )
            return url_candidate, "manual"

    if jd_text and jd_text.strip():
        logger.info("[JD Scraper] Using manually pasted JD text (%d chars)", len(jd_text))
        return jd_text.strip(), "manual"

    raise ValueError("[JD Scraper] Must provide either jd_url or jd_text.")


async def scrape_url(url: str) -> str:
    """
    Fetch a URL and extract clean text content.

    Args:
        url: Target URL to scrape.

    Returns:
        Cleaned text content of the page.

    Raises:
        RuntimeError: If the HTTP request fails or parsing errors occur.
    """
    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=30.0
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()

        # Extract text
        raw_text = soup.get_text(separator="\n")

        # Clean up whitespace
        lines = [line.strip() for line in raw_text.splitlines()]
        lines = [line for line in lines if line]  # remove empty lines
        clean_text = "\n".join(lines)

        # Collapse multiple consecutive blank lines
        clean_text = re.sub(r"\n{3,}", "\n\n", clean_text)

        logger.info(
            "[JD Scraper] Scraped successfully. Characters extracted: %d", len(clean_text)
        )
        return clean_text

    except httpx.HTTPStatusError as e:
        raise RuntimeError(
            f"[JD Scraper] HTTP error {e.response.status_code} for URL: {url}"
        ) from e
    except Exception as e:
        raise RuntimeError(f"[JD Scraper] Failed to scrape URL: {url} — {e}") from e
