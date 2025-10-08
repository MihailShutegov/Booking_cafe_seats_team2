from typing import TYPE_CHECKING, List

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Booking, Cafe


class Table(Base):
    __tablename__ = 'tables'

    description: Mapped[str] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=False,
    )
    seat_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    cafe_id: Mapped[int] = mapped_column(
        ForeignKey('cafes.id', ondelete='RESTRICT'),
        nullable=False,
    )
    cafe: Mapped['Cafe'] = relationship(
        'Cafe', back_populates='tables',
    )
    bookings: Mapped[List['Booking']] = relationship(
        'Booking',
        secondary='booking_tables',
        back_populates='tables',
        cascade='save-update, merge',
    )

    __table_args__ = (
        CheckConstraint(
            f'seat_number >= {Constants.MIN_SEAT_NUMBER} AND '
            f'seat_number <= {Constants.MAX_SEAT_NUMBER}',
            name='check_seat_number_range',
        ),
    )

    def __str__(self):
        return f'Table №{self.id} for {self.seat_number} seats number.'
