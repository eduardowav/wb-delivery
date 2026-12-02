"""Testes de integração contra Postgres real.

URL vem de WB_TEST_DATABASE_URL (CI) ou de backend/.env.test (máquina local).
Sem banco disponível, os testes de integração são pulados com aviso claro.
"""

import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

ENV_FILE = Path(__file__).resolve().parents[2] / ".env.test"


def _test_database_url() -> str | None:
    if url := os.environ.get("WB_TEST_DATABASE_URL"):
        return url
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("WB_TEST_DATABASE_URL="):
                return line.split("=", 1)[1].strip() or None
    return None


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    url = _test_database_url()
    if not url:
        pytest.skip("WB_TEST_DATABASE_URL não configurada (veja backend/.env.example)")
    eng = create_async_engine(url)
    try:
        yield eng
    finally:
        await eng.dispose()
