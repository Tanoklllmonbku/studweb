import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.users import services
from app.infrastructure.persistence.unit_of_work import UnitOfWork
from app.interfaces.api.deps import get_uow
from app.interfaces.api.schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])

UowDep = Annotated[UnitOfWork, Depends(get_uow)]


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, uow: UowDep):
    try:
        return await services.create_user(uow, **payload.model_dump())
    except services.UserAlreadyExistsError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Пользователь с таким email уже существует")


@router.get("", response_model=list[UserRead])
async def list_users(
    uow: UowDep,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await uow.users.list(limit=limit, offset=offset)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: uuid.UUID, uow: UowDep):
    try:
        return await services.get_user(uow, user_id)
    except services.UserNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Пользователь не найден")
