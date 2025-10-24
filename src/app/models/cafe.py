from typing import TYPE_CHECKING, List, Optional
from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

from .associations import cafe_actions, cafe_dishes, cafe_managers

if TYPE_CHECKING:
    from app.models import Action, Booking, Dish, Media, Table, TimeSlot, User


class Cafe(Base):
    __tablename__ = 'cafes'

    name: Mapped[str] = mapped_column(
        String(Constants.STRING_LEN),
        nullable=False,
        unique=True,
    )
    address: Mapped[str] = mapped_column(
        String(Constants.STRING_LEN),
        nullable=False,
    )
    phone: Mapped[str] = mapped_column(
        String(Constants.STRING_LEN),
        nullable=False,
        unique=True,
    )
    description: Mapped[str] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=False,
    )
    managers: Mapped[List['User']] = relationship(
        'User',
        secondary=cafe_managers,
        back_populates='managed_cafes',
        cascade='save-update, merge',
        overlaps='managed_cafes',
        lazy='selectin',
    )
    photo_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey('media.id', ondelete='RESTRICT'),
        unique=True,
        nullable=False,
    )
    photo: Mapped[Optional['Media']] = relationship(
        'Media',
        lazy='selectin',
    )
    tables: Mapped[List['Table']] = relationship(
        'Table',
        back_populates='cafe',
        cascade='save-update, merge',
        lazy='selectin',
    )
    time_slots: Mapped[List['TimeSlot']] = relationship(
        'TimeSlot',
        back_populates='cafe',
        cascade='save-update, merge',
        lazy='selectin',
    )
    bookings: Mapped[List['Booking']] = relationship(
        'Booking', back_populates='cafe',
        cascade='save-update, merge',
        lazy='selectin',
    )
    dishes: Mapped[List['Dish']] = relationship(
        'Dish',
        secondary=cafe_dishes,
        back_populates='cafes',
        cascade='save-update, merge',
        lazy='selectin',
    )
    actions: Mapped[List['Action']] = relationship(
        'Action',
        secondary=cafe_actions,
        back_populates='cafes',
        cascade='save-update, merge',
        lazy='selectin',
    )

    def __str__(self) -> str:
        return f'Cafe {self.name}.'
