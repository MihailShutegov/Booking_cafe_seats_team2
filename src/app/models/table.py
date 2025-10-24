from typing import TYPE_CHECKING, List

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Booking, Cafe


class Table(Base):
    __tablename__ = 'tables'

    cafe_id: Mapped[int] = mapped_column(
        ForeignKey('cafes.id', ondelete='CASCADE'), nullable=False, index=True,
    )
    seat_number: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Связи
    cafe: Mapped["Cafe"] = relationship('Cafe', back_populates='tables')
    bookings: Mapped[List['Booking']] = relationship(
        'Booking',
        secondary='booking_tables',
        back_populates='tables',
        cascade='save-update, merge',
    )
