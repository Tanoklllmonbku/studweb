import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UserRole(str, enum.Enum):
    """Права доступа. Набор ролей — стартовый, расширяется по мере необходимости."""

    USER = "user"
    TEACHER = "teacher"
    ADMIN = "admin"
    DEV = "developer"


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    pass_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", values_callable=lambda e: [m.value for m in e]),
        default=UserRole.USER,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    profile: Mapped["UserProfileModel | None"] = relationship(
        back_populates="user",
        uselist=False,  # 1:1
        cascade="all, delete-orphan",
        lazy="joined",
    )


class UserProfileModel(Base):
    __tablename__ = "user_profiles"

    # UID — одновременно PK и FK на users.id, что на уровне БД гарантирует связь 1:1
    uid: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)  # Ф
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)  # И
    middle_name: Mapped[str | None] = mapped_column(String(100), nullable=True)  # О
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)

    user: Mapped[UserModel] = relationship(back_populates="profile")
