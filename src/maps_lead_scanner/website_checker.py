"""Website quality assessment for discovered businesses."""

from __future__ import annotations

import re
import urllib.parse

import httpx

from .models import (
    BUILDER_FOOTER_SIGNATURES,
    FREE_BUILDER_PATTERNS,
    SiteStatus,
)


def _classify_url(url: str) -> SiteStatus | None:
    """Classify a URL by its domain structure alone.

    Returns SiteStatus if determinable from URL, None if need HTTP check.
    """
    if not url:
        return SiteStatus.NO_WEBSITE

    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    try:
        parsed = urllib.parse.urlparse(url)
        hostname = parsed.hostname or ""
    except ValueError:
        return SiteStatus.POOR_QUALITY

    # Check for known free builder subdomains
    for pattern in FREE_BUILDER_PATTERNS:
        if hostname.endswith(f".{pattern}") or hostname == pattern:
            return SiteStatus.FREE_SUBDOMAIN

    # HTTP site is a red flag
    if parsed.scheme == "http":
        return SiteStatus.POOR_QUALITY

    return None  # Need HTTP check


async def check_website(
    url: str,
    timeout_sec: float = 10.0,
) -> SiteStatus:
    """Check a website URL and classify its quality.

    Performs a quick HTTP GET and inspects the response:
    - Response status and timing
    - HTML content for builder platform footprints
    - Domain structure for known free subdomain patterns

    Args:
        url: The website URL to check.
        timeout_sec: HTTP request timeout in seconds.

    Returns:
        SiteStatus classification.
    """
    # Fast path: URL-only classification
    url_status = _classify_url(url)
    if url_status is not None:
        return url_status

    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    try:
        async with httpx.AsyncClient(timeout=timeout_sec, follow_redirects=True) as client:
            resp = await client.get(
                url,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/125.0.0.0 Safari/537.36"
                    ),
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
                },
            )

            if resp.status_code >= 400:
                return SiteStatus.POOR_QUALITY

            # Check response timing — slow sites are poor quality
            if resp.elapsed.total_seconds() > 5.0:
                return SiteStatus.POOR_QUALITY

            html = resp.text.lower()

            # Check for builder platform footprints in body text
            body_match = re.search(r"<body[^>]*>(.*?)</body>", html, re.DOTALL)
            body_text = body_match.group(1) if body_match else html

            for signature in BUILDER_FOOTER_SIGNATURES:
                if signature in body_text:
                    return SiteStatus.BUILDER_PLATFORM

            # Heuristic: very short HTML suggests a stub/broken page
            if len(html) < 500:
                return SiteStatus.POOR_QUALITY

            return SiteStatus.MODERN

    except (httpx.TimeoutException, httpx.ConnectError, httpx.ConnectTimeout):
        return SiteStatus.POOR_QUALITY
    except Exception:
        return SiteStatus.POOR_QUALITY
