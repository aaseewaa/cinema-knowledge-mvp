from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Film(TimestampMixin, Base):
    __tablename__ = 'films'

    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[Optional[int]] = mapped_column(Integer, unique=True, index=True)
    imdb_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    wikidata_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(512), index=True)
    original_title: Mapped[Optional[str]] = mapped_column(String(512))
    overview: Mapped[Optional[str]] = mapped_column(Text)
    tagline: Mapped[Optional[str]] = mapped_column(String(1024))
    release_date: Mapped[Optional[date]] = mapped_column(Date)
    runtime_minutes: Mapped[Optional[int]] = mapped_column(Integer)
    status: Mapped[Optional[str]] = mapped_column(String(128))
    original_language: Mapped[Optional[str]] = mapped_column(String(16))
    poster_url: Mapped[Optional[str]] = mapped_column(String(1024))
    backdrop_url: Mapped[Optional[str]] = mapped_column(String(1024))
    tmdb_vote_average: Mapped[Optional[float]] = mapped_column(Float)
    omdb_imdb_rating: Mapped[Optional[float]] = mapped_column(Float)
    omdb_votes: Mapped[Optional[str]] = mapped_column(String(64))
    awards: Mapped[Optional[str]] = mapped_column(Text)
    metascore: Mapped[Optional[str]] = mapped_column(String(32))
    rotten_tomatoes: Mapped[Optional[str]] = mapped_column(String(32))
    production_notes: Mapped[Optional[str]] = mapped_column(Text)

    genres: Mapped[list[Genre]] = relationship('Genre', secondary='film_genres', back_populates='films')
    countries: Mapped[list[Country]] = relationship('Country', secondary='film_countries', back_populates='films')
    people_links: Mapped[list[FilmPersonRole]] = relationship('FilmPersonRole', back_populates='film', cascade='all, delete-orphan')
    outgoing_relations: Mapped[list[FilmRelation]] = relationship(
        'FilmRelation', foreign_keys='FilmRelation.film_id', back_populates='film', cascade='all, delete-orphan'
    )
    incoming_relations: Mapped[list[FilmRelation]] = relationship(
        'FilmRelation', foreign_keys='FilmRelation.related_film_id', back_populates='related_film', cascade='all, delete-orphan'
    )
    sources: Mapped[list[SourceRecord]] = relationship('SourceRecord', back_populates='film', cascade='all, delete-orphan')


class Person(TimestampMixin, Base):
    __tablename__ = 'people'

    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[Optional[int]] = mapped_column(Integer, unique=True, index=True)
    imdb_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    wikidata_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(512), index=True)
    original_name: Mapped[Optional[str]] = mapped_column(String(512))
    biography: Mapped[Optional[str]] = mapped_column(Text)
    birthday: Mapped[Optional[date]] = mapped_column(Date)
    deathday: Mapped[Optional[date]] = mapped_column(Date)
    place_of_birth: Mapped[Optional[str]] = mapped_column(String(512))
    profile_url: Mapped[Optional[str]] = mapped_column(String(1024))

    film_links: Mapped[list[FilmPersonRole]] = relationship('FilmPersonRole', back_populates='person', cascade='all, delete-orphan')


class Genre(TimestampMixin, Base):
    __tablename__ = 'genres'

    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[Optional[int]] = mapped_column(Integer, unique=True, index=True)
    wikidata_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(256), unique=True, index=True)

    films: Mapped[list[Film]] = relationship('Film', secondary='film_genres', back_populates='genres')


class Country(TimestampMixin, Base):
    __tablename__ = 'countries'

    id: Mapped[int] = mapped_column(primary_key=True)
    iso_code: Mapped[Optional[str]] = mapped_column(String(8), unique=True, index=True)
    wikidata_id: Mapped[Optional[str]] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(256), unique=True, index=True)

    films: Mapped[list[Film]] = relationship('Film', secondary='film_countries', back_populates='countries')


class FilmGenre(Base):
    __tablename__ = 'film_genres'

    film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), primary_key=True)
    genre_id: Mapped[int] = mapped_column(ForeignKey('genres.id', ondelete='CASCADE'), primary_key=True)


class FilmCountry(Base):
    __tablename__ = 'film_countries'

    film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey('countries.id', ondelete='CASCADE'), primary_key=True)


class FilmPersonRole(TimestampMixin, Base):
    __tablename__ = 'film_person_roles'
    __table_args__ = (UniqueConstraint('film_id', 'person_id', 'role', 'department', name='uq_film_person_role'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), index=True)
    person_id: Mapped[int] = mapped_column(ForeignKey('people.id', ondelete='CASCADE'), index=True)
    role: Mapped[str] = mapped_column(String(256), index=True)
    department: Mapped[Optional[str]] = mapped_column(String(256))
    character_name: Mapped[Optional[str]] = mapped_column(String(512))
    order_index: Mapped[Optional[int]] = mapped_column(Integer)
    is_cast: Mapped[bool] = mapped_column(Boolean, default=False)

    film: Mapped[Film] = relationship('Film', back_populates='people_links')
    person: Mapped[Person] = relationship('Person', back_populates='film_links')


class FilmRelation(TimestampMixin, Base):
    __tablename__ = 'film_relations'
    __table_args__ = (UniqueConstraint('film_id', 'related_film_id', 'relation_type', name='uq_film_relation'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), index=True)
    related_film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), index=True)
    relation_type: Mapped[str] = mapped_column(String(128), index=True)
    source_name: Mapped[str] = mapped_column(String(64), index=True)
    weight: Mapped[Optional[float]] = mapped_column(Float)
    note: Mapped[Optional[str]] = mapped_column(Text)

    film: Mapped[Film] = relationship('Film', foreign_keys=[film_id], back_populates='outgoing_relations')
    related_film: Mapped[Film] = relationship('Film', foreign_keys=[related_film_id], back_populates='incoming_relations')


class SourceRecord(TimestampMixin, Base):
    __tablename__ = 'source_records'

    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey('films.id', ondelete='CASCADE'), index=True)
    source_name: Mapped[str] = mapped_column(String(64), index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    payload_json: Mapped[str] = mapped_column(Text)

    film: Mapped[Film] = relationship('Film', back_populates='sources')
