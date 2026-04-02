from __future__ import annotations

from app.clients.base import BaseHTTPClient
from app.core.config import get_settings

settings = get_settings()


class OMDbClient(BaseHTTPClient):
    def __init__(self) -> None:
        super().__init__(base_url=settings.omdb_base_url)

    '''async def get_by_imdb_id(self, imdb_id: str) -> dict | None:
        if not imdb_id or not settings.omdb_api_key:
            return None
        payload = await self.get('', params={'apikey': settings.omdb_api_key, 'i': imdb_id, 'plot': 'full'})
        if payload.get('Response') == 'False':
            return None
        return payload'''
    async def get_by_imdb_id(self, imdb_id: str) -> dict | None:
        return None
