from sqlalchemy import event
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncEngine, AsyncSession

from app.config import settings

_is_sqlite = settings.database_url.startswith("sqlite")

engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
)

if _is_sqlite:
    # В SQLite внешние ключи по умолчанию не проверяются
    @event.listens_for(engine.sync_engine, "connect")
    def _enable_sqlite_fk(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# expire_on_commit=False — объекты остаются читаемыми после commit()
AsyncSessionLocal = async_sessionmaker(bind=engine,class_=AsyncSession, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db() -> None:
    """Создаёт таблицы. Для продакшена заменить на миграции (Alembic)."""
    from app.infrastructure.persistence import models  # noqa: F401  (регистрация моделей)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
