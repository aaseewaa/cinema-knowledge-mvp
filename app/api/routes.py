from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_db
from app.schemas.film import FilmListResponse, FilmOut, ManualFilmCreate, PersonRoleOut, RelationOut
from app.services.ingestion import IngestionService
from app.services.repository import FilmRepository
from app.tasks.celery_app import ingest_tmdb_movie_task

router = APIRouter()


def serialize_film(film) -> FilmOut:
    people = [
        PersonRoleOut(
            person_id=link.person.id,
            name=link.person.name,
            role=link.role,
            department=link.department,
            character_name=link.character_name,
            is_cast=link.is_cast,
        )
        for link in sorted(film.people_links, key=lambda x: (not x.is_cast, x.order_index or 9999, x.role))
    ]
    relations = [
        RelationOut(
            related_film_id=rel.related_film.id,
            related_title=rel.related_film.title,
            relation_type=rel.relation_type,
            source_name=rel.source_name,
            weight=rel.weight,
        )
        for rel in film.outgoing_relations
    ]
    return FilmOut(
        id=film.id,
        tmdb_id=film.tmdb_id,
        imdb_id=film.imdb_id,
        wikidata_id=film.wikidata_id,
        title=film.title,
        original_title=film.original_title,
        overview=film.overview,
        release_date=film.release_date,
        runtime_minutes=film.runtime_minutes,
        tmdb_vote_average=film.tmdb_vote_average,
        omdb_imdb_rating=film.omdb_imdb_rating,
        awards=film.awards,
        genres=[g.name for g in film.genres],
        countries=[c.name for c in film.countries],
        people=people,
        relations=relations,
        created_at=film.created_at,
        updated_at=film.updated_at,
    )


@router.get('/health')
def healthcheck() -> dict:
    return {'status': 'ok'}


@router.post('/ingest/tmdb/{tmdb_id}')
async def ingest_tmdb_movie(tmdb_id: int, db: Session = Depends(get_db)) -> dict:
    service = IngestionService(db)
    try:
        return await service.ingest_tmdb_movie(tmdb_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post('/ingest/tmdb/{tmdb_id}/async')
def ingest_tmdb_movie_async(tmdb_id: int) -> dict:
    task = ingest_tmdb_movie_task.delay(tmdb_id)
    return {'task_id': task.id, 'status': 'queued', 'tmdb_id': tmdb_id}


@router.get('/films', response_model=FilmListResponse)
def list_films(
    sort_by: str = Query(default='title', pattern='^(title|year|tmdb_rating|imdb_rating|created_at)$'),
    sort_order: str = Query(default='asc', pattern='^(asc|desc)$'),
    db: Session = Depends(get_db),
) -> FilmListResponse:
    repo = FilmRepository(db)
    items, total = repo.list_films(sort_by=sort_by, sort_order=sort_order)
    return FilmListResponse(items=[serialize_film(item) for item in items], total=total)


@router.get('/films/{film_id}', response_model=FilmOut)
def get_film(film_id: int, db: Session = Depends(get_db)) -> FilmOut:
    repo = FilmRepository(db)
    film = repo.get_film(film_id)
    if not film:
        raise HTTPException(status_code=404, detail='Film not found')
    return serialize_film(film)


@router.post('/films/manual', response_model=FilmOut)
def create_manual_film(payload: ManualFilmCreate, db: Session = Depends(get_db)) -> FilmOut:
    repo = FilmRepository(db)
    film = repo.create_manual_film(payload.model_dump(exclude={'genres', 'countries'}))
    db.commit()
    db.refresh(film)
    film = repo.get_film(film.id)
    return serialize_film(film)
