"""Yandex Maps scanner using Playwright."""

from __future__ import annotations

import asyncio
import re
from collections.abc import AsyncIterator

from playwright.async_api import Browser, Page, Playwright, async_playwright

from .models import Business


class YandexMapsScanner:
    """Scans Yandex Maps for businesses matching a search query.

    Opens browser, searches Yandex Maps for a niche+city combination,
    extracts business cards, and yields Business objects.

    Usage:
        async with YandexMapsScanner(headless=True) as scanner:
            async for biz in scanner.search("ремонт обуви", "Калуга"):
                print(biz.name, biz.website_url)
    """

    YANDEX_MAPS_BASE = "https://yandex.com/maps/"
    MAX_RESULTS = 30

    def __init__(
        self,
        headless: bool = True,
        timeout_ms: int = 30_000,
        locale: str = "ru",
    ) -> None:
        self._headless = headless
        self._timeout_ms = timeout_ms
        self._locale = locale
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._page: Page | None = None

    async def __aenter__(self) -> YandexMapsScanner:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self._headless,
        )
        ctx = await self._browser.new_context(locale=self._locale)
        self._page = await ctx.new_page()
        await self._page.set_viewport_size({"width": 1280, "height": 900})
        return self

    async def __aexit__(self, *args: object) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def search(
        self,
        query: str,
        city: str = "",
        max_results: int = MAX_RESULTS,
    ) -> AsyncIterator[Business]:
        """Search Yandex Maps and yield discovered businesses.

        Args:
            query: Search term (e.g. "ремонт обуви").
            city: City name to scope the search.
            max_results: Maximum businesses to yield.

        Yields:
            Business objects with name, website URL, phone, rating, address.
        """
        if self._page is None:
            return

        full_query = f"{query} {city}".strip()
        url = f"{self.YANDEX_MAPS_BASE}?text={full_query}&lang=ru"
        await self._page.goto(url, wait_until="domcontentloaded")
        await self._page.wait_for_timeout(2000)

        for _ in range(6):
            await self._page.keyboard.press("End")
            await self._page.wait_for_timeout(800)

        await self._page.wait_for_timeout(1500)

        cards = await self._page.query_selector_all(
            "[role='listbox'] > li, "
            ".search-list-view__list > li, "
            ".business-list-view__item"
        )

        seen: set[str] = set()
        count = 0

        for card in cards:
            if count >= max_results:
                break

            try:
                name_el = await card.query_selector(
                    ".business-card-view__title, "
                    ".search-business-snippet-view__title, "
                    "h2"
                )
            except Exception:
                continue
            if not name_el:
                continue
            name = (await name_el.inner_text()).strip()
            if not name or name in seen:
                continue
            seen.add(name)

            addr_el = await card.query_selector(
                ".business-card-view__address, "
                ".search-business-snippet-view__address"
            )
            address = (await addr_el.inner_text()).strip() if addr_el else ""

            rating_el = await card.query_selector(
                ".business-card-view__rating-value, "
                "[class*='rating'] [class*='value']"
            )
            rating = 0.0
            if rating_el:
                try:
                    rating = float((await rating_el.inner_text()).replace(",", "."))
                except (ValueError, TypeError):
                    rating = 0.0

            reviews_el = await card.query_selector(
                ".business-card-view__reviews, [class*='reviews']"
            )
            reviews_text = (await reviews_el.inner_text()) if reviews_el else ""
            m = re.findall(r"(\d+)", reviews_text)
            review_count = int(m[0]) if m else 0

            website_url = ""
            try:
                selector = (
                    "a[href*='redirect'], "
                    "a[data-statlog='sidebar.actions.website']"
                )
                site_el = await card.query_selector(selector)
            except Exception:
                site_el = None
            if site_el:
                website_url = (await site_el.get_attribute("href")) or ""
                if "redirect" in website_url or (
                    "yandex.ru" in website_url and "/maps/" not in website_url
                ):
                    website_url = ""

            if not website_url:
                try:
                    site_el2 = await card.query_selector(
                        "a[href^='http']:not([href*='yandex'])"
                    )
                except Exception:
                    site_el2 = None
                if site_el2:
                    website_url = (await site_el2.get_attribute("href")) or ""

            phone = ""
            try:
                phone_el = await card.query_selector(
                    ".business-card-view__phone, [class*='phone']"
                )
                if phone_el:
                    phone = (await phone_el.inner_text()).strip()
            except Exception:
                pass

            count += 1
            yield Business(
                name=name,
                city=city,
                address=address,
                phone=phone,
                website_url=website_url,
                rating=rating,
                review_count=review_count,
                category=query,
                yandex_url=url,
                has_website=bool(website_url),
            )

            await asyncio.sleep(0.1)
