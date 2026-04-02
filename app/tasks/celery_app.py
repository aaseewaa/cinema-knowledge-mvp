from __future__ import annotations

import asyncio

from celery import Celery

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.services.ingestion import IngestionService

settings = get_settings()
celery_app = Celery('cinema_mvp', broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name='ingest_tmdb_movie_task')
def ingest_tmdb_movie_task(tmdb_id: int) -> dict:
    db = SessionLocal()
    try:
        service = IngestionService(db)
        return asyncio.run(service.ingest_tmdb_movie(tmdb_id))
    finally:
        db.close()
