"""Unit of Work: uma transação Postgres por caso de uso (regras ⚛, ADR 0003)."""

from collections.abc import AsyncIterator

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from wb.platform.db import UnitOfWork

TABLE = "uow_probe"


@pytest.fixture
async def probe_table(engine: AsyncEngine) -> AsyncIterator[None]:
    async with engine.begin() as conn:
        await conn.execute(text(f"drop table if exists {TABLE}"))
        await conn.execute(text(f"create table {TABLE} (id int primary key)"))
    yield
    async with engine.begin() as conn:
        await conn.execute(text(f"drop table if exists {TABLE}"))


async def count_rows(engine: AsyncEngine) -> int:
    async with engine.connect() as conn:
        return (await conn.execute(text(f"select count(*) from {TABLE}"))).scalar_one()


@pytest.mark.usefixtures("probe_table")
async def test_commit_persists_everything(engine: AsyncEngine) -> None:
    async with UnitOfWork(engine) as uow:
        await uow.connection.execute(text(f"insert into {TABLE} values (1), (2)"))
        await uow.commit()
    assert await count_rows(engine) == 2


@pytest.mark.usefixtures("probe_table")
async def test_without_commit_nothing_is_saved(engine: AsyncEngine) -> None:
    async with UnitOfWork(engine) as uow:
        await uow.connection.execute(text(f"insert into {TABLE} values (1)"))
    assert await count_rows(engine) == 0


@pytest.mark.usefixtures("probe_table")
async def test_error_in_the_middle_rolls_back_all_steps(engine: AsyncEngine) -> None:
    # Ex.: RN11.1 — cancela pedido e estorna; se o estorno falhar, nada muda.
    with pytest.raises(RuntimeError):
        async with UnitOfWork(engine) as uow:
            await uow.connection.execute(text(f"insert into {TABLE} values (1)"))
            raise RuntimeError("falha no passo 2")
    assert await count_rows(engine) == 0


@pytest.mark.usefixtures("probe_table")
async def test_cannot_commit_twice(engine: AsyncEngine) -> None:
    async with UnitOfWork(engine) as uow:
        await uow.commit()
        with pytest.raises(RuntimeError):
            await uow.commit()


async def test_connection_is_only_available_inside_the_block(engine: AsyncEngine) -> None:
    uow = UnitOfWork(engine)
    with pytest.raises(RuntimeError):
        _ = uow.connection
