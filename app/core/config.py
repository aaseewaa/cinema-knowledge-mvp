from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = Field(default='cinema-knowledge-mvp', alias='APP_NAME')
    app_env: str = Field(default='dev', alias='APP_ENV')
    app_debug: bool = Field(default=True, alias='APP_DEBUG')
    app_host: str = Field(default='0.0.0.0', alias='APP_HOST')
    app_port: int = Field(default=8000, alias='APP_PORT')
    api_prefix: str = Field(default='/api/v1', alias='API_PREFIX')

    database_url: str = Field(alias='DATABASE_URL')
    redis_url: str = Field(alias='REDIS_URL')

    tmdb_api_key: str = Field(default='', alias='TMDB_API_KEY')
    omdb_api_key: str = Field(default='', alias='OMDB_API_KEY')
    tmdb_base_url: str = Field(default='https://api.themoviedb.org/3', alias='TMDB_BASE_URL')
    omdb_base_url: str = Field(default='https://www.omdbapi.com/', alias='OMDB_BASE_URL')
    wikidata_sparql_url: str = Field(
        default='https://query.wikidata.org/bigdata/namespace/wdq/sparql', alias='WIKIDATA_SPARQL_URL'
    )
    letterboxd_enabled: bool = Field(default=False, alias='LETTERBOXD_ENABLED')
    letterboxd_base_url: str = Field(default='https://letterboxd.com', alias='LETTERBOXD_BASE_URL')
    request_timeout: int = Field(default=30, alias='REQUEST_TIMEOUT')


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
