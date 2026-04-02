from __future__ import annotations

from sqlalchemy.orm import Session

from app.clients.letterboxd import LetterboxdClient
from app.clients.tmdb import TMDbClient
from app.services.normalizer import FilmNormalizer
from app.services.repository import FilmRepository


class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.tmdb = TMDbClient()
        self.letterboxd = LetterboxdClient()
        self.normalizer = FilmNormalizer()
        self.repository = FilmRepository(db)

    async def ingest_tmdb_movie(self, tmdb_id: int) -> dict:
        tmdb_payload = await self.tmdb.get_movie_bundle(tmdb_id)

        omdb_payload = None
        wikidata_payload = None
        letterboxd_payload = None

        film_slug = None
        if tmdb_payload.get("title"):
            film_slug = tmdb_payload["title"].lower().replace(" ", "-")

        try:
            letterboxd_payload = await self.letterboxd.fetch_curated_data(film_slug)
        except Exception:
            letterboxd_payload = None

        normalized = self.normalizer.normalize(
            tmdb_payload,
            omdb_payload,
            wikidata_payload,
            letterboxd_payload,
        )

        film = self.repository.upsert_full_film(normalized)

        return {
            "film_id": film.id,
            "title": film.title,
            "tmdb_id": film.tmdb_id,
            "status": "ingested",
        }