from fastapi import FastAPI

from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging()

app = FastAPI(title=settings.app_name, debug=settings.app_debug)
app.include_router(router, prefix=settings.api_prefix)


@app.get('/')
def root() -> dict:
    return {'app': settings.app_name, 'docs': '/docs'}
