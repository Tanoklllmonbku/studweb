from typing import Iterator

from app.infrastructure.persistence.unit_of_work import UnitOfWork


def get_uow() -> Iterator[UnitOfWork]:
    """Зависимость FastAPI: один UnitOfWork на запрос."""
    with UnitOfWork() as uow:
        yield uow
