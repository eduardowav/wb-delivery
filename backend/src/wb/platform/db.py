"""Acesso ao Postgres: engine assíncrona e Unit of Work (uma transação por caso de uso).

Uso na camada de aplicação:

    async with UnitOfWork(engine) as uow:
        repo = OrderRepository(uow.connection)
        ...
        await uow.commit()

Sem `commit()` explícito — ou se qualquer exceção escapar do bloco — tudo é desfeito.
É assim que as regras atômicas (RN10, RN11.1, RN12, RN13, RN15) ficam "tudo ou nada".
"""

from __future__ import annotations

from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncTransaction,
    create_async_engine,
)


def create_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True)


class UnitOfWork:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine
        self._connection: AsyncConnection | None = None
        self._transaction: AsyncTransaction | None = None
        self._committed = False

    @property
    def connection(self) -> AsyncConnection:
        if self._connection is None:
            raise RuntimeError("UnitOfWork fora do bloco `async with`.")
        return self._connection

    async def __aenter__(self) -> Self:
        self._connection = await self._engine.connect()
        self._transaction = await self._connection.begin()
        self._committed = False
        return self

    async def commit(self) -> None:
        if self._transaction is None:
            raise RuntimeError("UnitOfWork fora do bloco `async with`.")
        if self._committed:
            raise RuntimeError("UnitOfWork já confirmada; abra outra para nova transação.")
        await self._transaction.commit()
        self._committed = True

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        try:
            if self._transaction is not None and self._transaction.is_active:
                await self._transaction.rollback()
        finally:
            if self._connection is not None:
                await self._connection.close()
            self._connection = None
            self._transaction = None
