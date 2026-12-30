from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import register_error_handlers
from app.api.health.router import router as health_router
from app.api.users.router import router as users_router
from app.config import Config
from app.storage import build_storage


def create_app(config: Config | None = None) -> FastAPI:
    config = config or Config()
    storage = build_storage(config)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        yield
        storage.close()

    app = FastAPI(title="Users API", lifespan=lifespan)
    app.state.config = config
    app.state.storage = storage
    register_error_handlers(app)
    app.include_router(health_router)
    app.include_router(users_router)
    return app


app = create_app()
