from __future__ import annotations

from app.clients.base import BaseHTTPClient
from app.core.config import get_settings

settings = get_settings()


class TMDbClient(BaseHTTPClient):
    def __init__(self) -> None:
        super().__init__(base_url=settings.tmdb_base_url, default_headers={'Accept': 'application/json'})

    async def get_movie_bundle(self, tmdb_id: int) -> dict:
        params = {
            'api_key': settings.tmdb_api_key,
            'append_to_response': 'credits,recommendations,similar,keywords,release_dates',
            'language': 'en-US',
        }
        return await self.get(f'/movie/{tmdb_id}', params=params)

    async def get_person(self, person_id: int) -> dict:
        return await self.get(f'/person/{person_id}', params={'api_key': settings.tmdb_api_key, 'language': 'en-US'})
