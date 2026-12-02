"""Configuração da aplicação, lida de variáveis de ambiente (prefixo WB_)."""

from enum import StrEnum
from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    TESTE = "teste"
    PRODUCAO = "producao"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="WB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Environment = Environment.LOCAL
    app_version: str = "0.1.0"

    # Banco (conexão direta ao Postgres do Supabase, driver asyncpg)
    database_url: SecretStr | None = None

    # Telegram
    telegram_bot_token: SecretStr | None = None
    telegram_bot_username: str = "wbdeliverytest_bot"
    telegram_webhook_secret: SecretStr | None = None

    # Supabase (Auth/Storage/Realtime)
    supabase_url: str | None = None

    # Origens permitidas para o painel (CORS)
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
