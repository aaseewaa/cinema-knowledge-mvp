from __future__ import annotations

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings

settings = get_settings()


class BaseHTTPClient:
    def __init__(self, base_url: str, default_headers: dict[str, str] | None = None):
        self.base_url = base_url
        self.default_headers = default_headers or {}

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
    async def get(self, path: str = '', *, params: dict | None = None, headers: dict | None = None) -> dict:
        merged_headers = {**self.default_headers, **(headers or {})}
        async with httpx.AsyncClient(base_url=self.base_url, timeout=settings.request_timeout, headers=merged_headers) as client:
            response = await client.get(path, params=params)
            response.raise_for_status()
            return response.json()

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
    async def get_text(self, path: str = '', *, params: dict | None = None, headers: dict | None = None) -> str:
        merged_headers = {**self.default_headers, **(headers or {})}
        async with httpx.AsyncClient(base_url=self.base_url, timeout=settings.request_timeout, headers=merged_headers) as client:
            response = await client.get(path, params=params)
            response.raise_for_status()
            return response.text
