"""Composição da aplicação: monta o FastAPI e liga as portas de entrada."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from wb.platform.config import Settings, get_settings


class HealthResponse(BaseModel):
    status: str
    env: str
    version: str


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="WB Delivery API", version=settings.app_version)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", response_model=HealthResponse, tags=["sistema"])
    async def health() -> HealthResponse:
        return HealthResponse(status="ok", env=settings.env.value, version=settings.app_version)

    return app


app = create_app()
