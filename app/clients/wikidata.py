from __future__ import annotations

import httpx

from app.core.config import get_settings

settings = get_settings()


class WikidataClient:
    async def query(self, sparql: str) -> dict:
        headers = {'Accept': 'application/sparql-results+json', 'User-Agent': 'cinema-knowledge-mvp/1.0'}
        async with httpx.AsyncClient(timeout=settings.request_timeout, headers=headers) as client:
            response = await client.get(settings.wikidata_sparql_url, params={'query': sparql, 'format': 'json'})
            response.raise_for_status()
            return response.json()
        async def get_film_context(self, imdb_id: str | None, title: str) -> dict:
            return {}

        """async def get_film_context(self, imdb_id: str | None, title: str) -> dict:
        if imdb_id:
            filter_block = f'?film wdt:P345 "{imdb_id}".'
        else:
            escaped_title = title.replace('"', '\\"')
            filter_block = f'?film rdfs:label "{escaped_title}"@en.'

        sparql = f''' 
   
        SELECT ?film ?filmLabel ?countryLabel ?genreLabel ?directorLabel WHERE {{
          {filter_block}
          OPTIONAL {{ ?film wdt:P495 ?country. }}
          OPTIONAL {{ ?film wdt:P136 ?genre. }}
          OPTIONAL {{ ?film wdt:P57 ?director. }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        LIMIT 50

        return await self.query(sparql)"""
