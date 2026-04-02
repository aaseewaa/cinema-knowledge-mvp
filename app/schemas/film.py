from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class PersonRoleOut(BaseModel):
    person_id: int
    name: str
    role: str
    department: Optional[str] = None
    character_name: Optional[str] = None
    is_cast: bool


class RelationOut(BaseModel):
    related_film_id: int
    related_title: str
    relation_type: str
    source_name: str
    weight: Optional[float] = None


class FilmOut(BaseModel):
    id: int
    tmdb_id: Optional[int] = None
    imdb_id: Optional[str] = None
    wikidata_id: Optional[str] = None
    title: str
    original_title: Optional[str] = None
    overview: Optional[str] = None
    release_date: Optional[date] = None
    runtime_minutes: Optional[int] = None
    tmdb_vote_average: Optional[float] = None
    omdb_imdb_rating: Optional[float] = None
    awards: Optional[str] = None
    genres: list[str] = []
    countries: list[str] = []
    people: list[PersonRoleOut] = []
    relations: list[RelationOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ManualFilmCreate(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    original_title: Optional[str] = None
    overview: Optional[str] = None
    release_date: Optional[date] = None
    runtime_minutes: Optional[int] = Field(default=None, ge=1)
    tmdb_vote_average: Optional[float] = None
    omdb_imdb_rating: Optional[float] = None
    awards: Optional[str] = None
    genres: list[str] = []
    countries: list[str] = []


class FilmListResponse(BaseModel):
    items: list[FilmOut]
    total: int
