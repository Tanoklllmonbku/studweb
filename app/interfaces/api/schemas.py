import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.infrastructure.persistence.models import UserRole


class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    last_name: str
    first_name: str
    middle_name: str | None
    phone: str | None


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    last_name: str = Field(min_length=1, max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=32)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: UserRole
    created_at: datetime
    updated_at: datetime
    profile: ProfileRead | None
