import uuid

from app.infrastructure.persistence.models import UserModel, UserProfileModel, UserRole
from app.infrastructure.persistence.unit_of_work import UnitOfWork
from app.infrastructure.security import hash_password


class UserAlreadyExistsError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


async def create_user(
    uow: UnitOfWork,
    *,
    email: str,
    password: str,
    last_name: str,
    first_name: str,
    middle_name: str | None = None,
    phone: str | None = None,
    role: UserRole = UserRole.USER,
) -> UserModel:
    """Создаёт пользователя и его профиль в одной транзакции."""
    email = email.lower()
    if await uow.users.get_by_email(email) is not None:
        raise UserAlreadyExistsError(email)

    user = UserModel(email=email, pass_hash=hash_password(password), role=role)
    user.profile = UserProfileModel(
        last_name=last_name,
        first_name=first_name,
        middle_name=middle_name,
        phone=phone,
    )
    await uow.users.add(user)
    await uow.commit()
    return user


async def get_user(uow: UnitOfWork, user_id: uuid.UUID) -> UserModel:
    user = await uow.users.get_by_id(user_id)
    if user is None:
        raise UserNotFoundError(str(user_id))
    return user
