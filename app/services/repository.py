from __future__ import annotations

import json

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Country, Film, FilmPersonRole, FilmRelation, Genre, Person, SourceRecord


class FilmRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_film_by_tmdb_id(self, tmdb_id: int) -> Film | None:
        return self.db.scalar(select(Film).where(Film.tmdb_id == tmdb_id))

    def get_film(self, film_id: int) -> Film | None:
        stmt: Select = (
            select(Film)
            .where(Film.id == film_id)
            .options(
                joinedload(Film.genres),
                joinedload(Film.countries),
                joinedload(Film.people_links).joinedload(FilmPersonRole.person),
                joinedload(Film.outgoing_relations).joinedload(FilmRelation.related_film),
            )
        )
        return self.db.scalar(stmt)

    def list_films(self, sort_by: str = 'title', sort_order: str = 'asc') -> tuple[list[Film], int]:
        mapping = {
            'title': Film.title,
            'year': Film.release_date,
            'tmdb_rating': Film.tmdb_vote_average,
            'imdb_rating': Film.omdb_imdb_rating,
            'created_at': Film.created_at,
        }
        order_column = mapping.get(sort_by, Film.title)
        order_expr = order_column.desc() if sort_order == 'desc' else order_column.asc()

        stmt = select(Film).options(joinedload(Film.genres), joinedload(Film.countries)).order_by(order_expr)
        items = self.db.scalars(stmt).unique().all()
        total = self.db.scalar(select(func.count()).select_from(Film)) or 0
        return items, total

    def create_manual_film(self, payload: dict) -> Film:
        film = Film(**payload)
        self.db.add(film)
        self.db.flush()
        return film

    def upsert_full_film(self, normalized: dict) -> Film:
        film_data = normalized['film']
        film = self.get_film_by_tmdb_id(film_data['tmdb_id'])
        if not film and film_data.get('imdb_id'):
            film = self.db.scalar(select(Film).where(Film.imdb_id == film_data['imdb_id']))

        if film:
            for key, value in film_data.items():
                setattr(film, key, value)
        else:
            film = Film(**film_data)
            self.db.add(film)
            self.db.flush()

        film.genres.clear()
        for genre_name in normalized['genres']:
            genre = self.db.scalar(select(Genre).where(Genre.name == genre_name))
            if not genre:
                genre = Genre(name=genre_name)
                self.db.add(genre)
                self.db.flush()
            film.genres.append(genre)

        film.countries.clear()
        for country_name in normalized['countries']:
            country = self.db.scalar(select(Country).where(Country.name == country_name))
            if not country:
                country = Country(name=country_name)
                self.db.add(country)
                self.db.flush()
            film.countries.append(country)

        self.db.query(FilmPersonRole).filter(FilmPersonRole.film_id == film.id).delete()
        for person_item in normalized['people']:
            person = None
            if person_item.get('tmdb_id'):
                person = self.db.scalar(select(Person).where(Person.tmdb_id == person_item['tmdb_id']))
            if not person:
                person = self.db.scalar(select(Person).where(Person.name == person_item['name']))
            if not person:
                person = Person(
                    tmdb_id=person_item.get('tmdb_id'),
                    name=person_item['name'],
                    original_name=person_item.get('original_name'),
                    profile_url=person_item.get('profile_url'),
                )
                self.db.add(person)
                self.db.flush()
            self.db.add(
                FilmPersonRole(
                    film_id=film.id,
                    person_id=person.id,
                    role=person_item['role'],
                    department=person_item.get('department'),
                    character_name=person_item.get('character_name'),
                    order_index=person_item.get('order_index'),
                    is_cast=person_item.get('is_cast', False),
                )
            )

        self.db.query(FilmRelation).filter(FilmRelation.film_id == film.id).delete()
        for relation in normalized['relations']:
            related = self.get_film_by_tmdb_id(relation['tmdb_id'])
            if not related:
                related = Film(tmdb_id=relation['tmdb_id'], title=relation['title'])
                self.db.add(related)
                self.db.flush()
            if related.id == film.id:
                continue
            self.db.add(
                FilmRelation(
                    film_id=film.id,
                    related_film_id=related.id,
                    relation_type=relation['relation_type'],
                    source_name='tmdb',
                    weight=None,
                )
            )

        self.db.query(SourceRecord).filter(SourceRecord.film_id == film.id).delete()
        for source_name, payload in normalized['source_payloads'].items():
            if payload is None:
                continue
            external_id = None
            if source_name == 'tmdb':
                external_id = str(payload.get('id'))
            elif source_name == 'omdb':
                external_id = payload.get('imdbID')
            elif source_name == 'letterboxd':
                external_id = payload.get('film_slug')
            self.db.add(
                SourceRecord(
                    film_id=film.id,
                    source_name=source_name,
                    external_id=external_id,
                    payload_json=json.dumps(payload, ensure_ascii=False),
                )
            )

        self.db.commit()
        self.db.refresh(film)
        return film
