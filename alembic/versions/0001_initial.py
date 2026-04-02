"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-04-01
"""
from alembic import op
import sqlalchemy as sa


revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'films',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('tmdb_id', sa.Integer(), nullable=True),
        sa.Column('imdb_id', sa.String(length=32), nullable=True),
        sa.Column('wikidata_id', sa.String(length=32), nullable=True),
        sa.Column('title', sa.String(length=512), nullable=False),
        sa.Column('original_title', sa.String(length=512), nullable=True),
        sa.Column('overview', sa.Text(), nullable=True),
        sa.Column('tagline', sa.String(length=1024), nullable=True),
        sa.Column('release_date', sa.Date(), nullable=True),
        sa.Column('runtime_minutes', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=128), nullable=True),
        sa.Column('original_language', sa.String(length=16), nullable=True),
        sa.Column('poster_url', sa.String(length=1024), nullable=True),
        sa.Column('backdrop_url', sa.String(length=1024), nullable=True),
        sa.Column('tmdb_vote_average', sa.Float(), nullable=True),
        sa.Column('omdb_imdb_rating', sa.Float(), nullable=True),
        sa.Column('omdb_votes', sa.String(length=64), nullable=True),
        sa.Column('awards', sa.Text(), nullable=True),
        sa.Column('metascore', sa.String(length=32), nullable=True),
        sa.Column('rotten_tomatoes', sa.String(length=32), nullable=True),
        sa.Column('production_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('tmdb_id'),
        sa.UniqueConstraint('imdb_id'),
        sa.UniqueConstraint('wikidata_id'),
    )
    op.create_index('ix_films_tmdb_id', 'films', ['tmdb_id'])
    op.create_index('ix_films_imdb_id', 'films', ['imdb_id'])
    op.create_index('ix_films_wikidata_id', 'films', ['wikidata_id'])
    op.create_index('ix_films_title', 'films', ['title'])

    op.create_table(
        'people',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('tmdb_id', sa.Integer(), nullable=True),
        sa.Column('imdb_id', sa.String(length=32), nullable=True),
        sa.Column('wikidata_id', sa.String(length=32), nullable=True),
        sa.Column('name', sa.String(length=512), nullable=False),
        sa.Column('original_name', sa.String(length=512), nullable=True),
        sa.Column('biography', sa.Text(), nullable=True),
        sa.Column('birthday', sa.Date(), nullable=True),
        sa.Column('deathday', sa.Date(), nullable=True),
        sa.Column('place_of_birth', sa.String(length=512), nullable=True),
        sa.Column('profile_url', sa.String(length=1024), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('tmdb_id'),
        sa.UniqueConstraint('imdb_id'),
        sa.UniqueConstraint('wikidata_id'),
    )
    op.create_index('ix_people_tmdb_id', 'people', ['tmdb_id'])
    op.create_index('ix_people_imdb_id', 'people', ['imdb_id'])
    op.create_index('ix_people_wikidata_id', 'people', ['wikidata_id'])
    op.create_index('ix_people_name', 'people', ['name'])

    op.create_table(
        'genres',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('tmdb_id', sa.Integer(), nullable=True),
        sa.Column('wikidata_id', sa.String(length=32), nullable=True),
        sa.Column('name', sa.String(length=256), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('tmdb_id'),
        sa.UniqueConstraint('wikidata_id'),
        sa.UniqueConstraint('name'),
    )
    op.create_index('ix_genres_tmdb_id', 'genres', ['tmdb_id'])
    op.create_index('ix_genres_wikidata_id', 'genres', ['wikidata_id'])
    op.create_index('ix_genres_name', 'genres', ['name'])

    op.create_table(
        'countries',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('iso_code', sa.String(length=8), nullable=True),
        sa.Column('wikidata_id', sa.String(length=32), nullable=True),
        sa.Column('name', sa.String(length=256), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('iso_code'),
        sa.UniqueConstraint('wikidata_id'),
        sa.UniqueConstraint('name'),
    )
    op.create_index('ix_countries_iso_code', 'countries', ['iso_code'])
    op.create_index('ix_countries_wikidata_id', 'countries', ['wikidata_id'])
    op.create_index('ix_countries_name', 'countries', ['name'])

    op.create_table('film_genres', sa.Column('film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), primary_key=True), sa.Column('genre_id', sa.Integer(), sa.ForeignKey('genres.id', ondelete='CASCADE'), primary_key=True))
    op.create_table('film_countries', sa.Column('film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), primary_key=True), sa.Column('country_id', sa.Integer(), sa.ForeignKey('countries.id', ondelete='CASCADE'), primary_key=True))

    op.create_table(
        'film_person_roles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), nullable=False),
        sa.Column('person_id', sa.Integer(), sa.ForeignKey('people.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(length=256), nullable=False),
        sa.Column('department', sa.String(length=256), nullable=True),
        sa.Column('character_name', sa.String(length=512), nullable=True),
        sa.Column('order_index', sa.Integer(), nullable=True),
        sa.Column('is_cast', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('film_id', 'person_id', 'role', 'department', name='uq_film_person_role'),
    )
    op.create_index('ix_film_person_roles_film_id', 'film_person_roles', ['film_id'])
    op.create_index('ix_film_person_roles_person_id', 'film_person_roles', ['person_id'])
    op.create_index('ix_film_person_roles_role', 'film_person_roles', ['role'])

    op.create_table(
        'film_relations',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), nullable=False),
        sa.Column('related_film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), nullable=False),
        sa.Column('relation_type', sa.String(length=128), nullable=False),
        sa.Column('source_name', sa.String(length=64), nullable=False),
        sa.Column('weight', sa.Float(), nullable=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('film_id', 'related_film_id', 'relation_type', name='uq_film_relation'),
    )
    op.create_index('ix_film_relations_film_id', 'film_relations', ['film_id'])
    op.create_index('ix_film_relations_related_film_id', 'film_relations', ['related_film_id'])
    op.create_index('ix_film_relations_relation_type', 'film_relations', ['relation_type'])
    op.create_index('ix_film_relations_source_name', 'film_relations', ['source_name'])

    op.create_table(
        'source_records',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('film_id', sa.Integer(), sa.ForeignKey('films.id', ondelete='CASCADE'), nullable=False),
        sa.Column('source_name', sa.String(length=64), nullable=False),
        sa.Column('external_id', sa.String(length=128), nullable=True),
        sa.Column('payload_json', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_source_records_film_id', 'source_records', ['film_id'])
    op.create_index('ix_source_records_source_name', 'source_records', ['source_name'])
    op.create_index('ix_source_records_external_id', 'source_records', ['external_id'])


def downgrade() -> None:
    op.drop_table('source_records')
    op.drop_table('film_relations')
    op.drop_table('film_person_roles')
    op.drop_table('film_countries')
    op.drop_table('film_genres')
    op.drop_table('countries')
    op.drop_table('genres')
    op.drop_table('people')
    op.drop_table('films')
