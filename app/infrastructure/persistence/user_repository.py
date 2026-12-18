import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models import UserModel


class UserRepository:
    """Доступ к таблицам users / user_profiles. Транзакциями не управляет — это задача UnitOfWork."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: UserModel) -> UserModel:
        self._session.add(user)
        await self._session.flush()  # получаем INSERT и ловим нарушения ограничений до commit
        return user

    async def get_by_id(self, user_id: uuid.UUID) -> UserModel | None:
        return await self._session.get(UserModel, user_id)

    async def get_by_email(self, email: str) -> UserModel | None:
        stmt = select(UserModel).where(UserModel.email == email.lower())
        result = await self._session.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def list(self, limit: int = 50, offset: int = 0) -> Sequence[UserModel]:
        stmt = select(UserModel).order_by(UserModel.created_at).limit(limit).offset(offset)
        result = await self._session.execute(stmt)
        return result.unique().scalars().all()

    async def delete(self, user: UserModel) -> None:
        await self._session.delete(user)
        await self._session.flush()
