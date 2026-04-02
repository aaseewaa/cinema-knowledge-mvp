from __future__ import annotations

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

from app.core.config import get_settings

settings = get_settings()


class LetterboxdClient:
    async def fetch_curated_data(self, film_slug: str | None = None) -> dict | None:
        if not settings.letterboxd_enabled or not film_slug:
            return None

        url = f"{settings.letterboxd_base_url}/film/{film_slug}/"
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(url, wait_until='networkidle')
            html = await page.content()
            await browser.close()

        soup = BeautifulSoup(html, 'html.parser')
        title = soup.title.text.strip() if soup.title else film_slug
        list_links = [a.get('href') for a in soup.select('a[href*="/list/"]')[:10]]
        return {'title': title, 'list_links': list_links, 'film_slug': film_slug}
