from typing import TYPE_CHECKING, List, Optional
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Cafe, Media


class Dish(Base):
    __tablename__ = 'dishes'

    name: Mapped[str] = mapped_column(
        String(Constants.STRING_LEN),
        nullable=False,
        unique=True,
    )
    description: Mapped[str] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=False,
    )
    price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )
    photo_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey('media.id', ondelete='RESTRICT'),
        unique=True,
        nullable=False,
    )
    photo: Mapped[Optional['Media']] = relationship(
        'Media', back_populates='dish',
    )
    cafes: Mapped[List['Cafe']] = relationship(
        'Cafe',
        secondary='cafe_dishes',
        back_populates='dishes',
        cascade='save-update, merge',
    )

    __table_args__ = (
        CheckConstraint('price > 0', name='check_price_positive'),
    )

    def __str__(self):
        return f'Dish: {self.name}.'
