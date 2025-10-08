from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

from sqlalchemy import LargeBinary
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Action, Cafe, Dish


class Media(Base):
    __tablename__ = "media"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    image: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False,
    )
    dish: Mapped[Optional['Dish']] = relationship(
        'Dish', back_populates='photo', uselist=False,
    )
    action: Mapped[Optional['Action']] = relationship(
        'Action', back_populates='photo', uselist=False,
    )
    cafe: Mapped[Optional['Cafe']] = relationship(
        'Cafe', back_populates='photo', uselist=False,
    )

    def __str__(self):
        return f'An image with id: {self.id}.'
