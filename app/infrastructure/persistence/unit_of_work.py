from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.infrastructure.persistence.database import AsyncSessionLocal
from app.infrastructure.persistence.user_repository import UserRepository


class UnitOfWork:
    """Асинхронный контекстный менеджер БД.
    Одна бизнес-транзакция = одна сессия БД.

    Использование:
        with UnitOfWork() as uow:
            uow.users.add(...)
            uow.commit()

    Если commit() не вызван или внутри блока возникло исключение — изменения откатываются.
    """

    session: AsyncSession
    users: UserRepository

    def __init__(self, session_factory: async_sessionmaker[AsyncSession] = AsyncSessionLocal) -> None:
        self._session_factory = session_factory
        
    def _constructor(self):
        pass

    async def __aenter__(self) -> "UnitOfWork":
        self.session = self._session_factory()
        self.users = UserRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        try:
            if exc_type is not None:
                await self.rollback()  # no-op, если commit уже выполнен
        finally:
            await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
