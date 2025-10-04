import enum

from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTable
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import Constants
from app.core.db import Base


class UserRole(enum.IntEnum):
    USER = 0
    MANAGER = 1
    ADMIN = 2


class User(SQLAlchemyBaseUserTable[int], Base):
    __tablename__ = 'users'

    # Переопределяем email, чтобы сделать его опциональным
    email: Mapped[str | None] = mapped_column(
        String(length=Constants.STRING_LEN),
        nullable=True,
    )

    username: Mapped[str] = mapped_column(
        String(length=Constants.STRING_LEN),
        index=False,
        )
    phone: Mapped[str | None] = mapped_column(
        String(length=Constants.STRING_LEN),
        nullable=True,
        )
    tg_id: Mapped[str | None] = mapped_column(
        String(length=Constants.STRING_LEN),
        nullable=True,
        )
    role: Mapped[UserRole] = mapped_column(
        Integer,
        default=UserRole.USER,
        nullable=False,
    )

    def __str__(self):
        return (
            f'User(id={self.id!r}, username={self.username!r}, '
            f'email={self.email!r}, phone={self.phone!r}, role={self.role!r})'
            )
