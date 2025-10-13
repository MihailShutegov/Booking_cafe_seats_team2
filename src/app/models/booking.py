from datetime import date
from enum import IntEnum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Cafe, Table, TimeSlot, User


class BookingStatus(IntEnum):
    BOOKING = 0
    CANCELED = 1
    ACTIVE = 2


class Booking(Base):
    __tablename__ = 'bookings'

    guest_number: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[Optional[str]] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=True,
    )
    status: Mapped[BookingStatus] = mapped_column(
        Integer,
        default=BookingStatus.BOOKING,
        nullable=False,
    )
    booking_date: Mapped[date] = mapped_column(Date, nullable=False)
    cafe_id: Mapped[int] = mapped_column(
        ForeignKey('cafes.id', ondelete='RESTRICT'),
        nullable=False,
    )
    cafe: Mapped['Cafe'] = relationship(
        'Cafe', back_populates='bookings',
        lazy='selectin',
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.id', ondelete='RESTRICT'),
        nullable=False,
    )
    user: Mapped['User'] = relationship(
        'User', back_populates='bookings', lazy='selectin',
    )
    tables: Mapped[List['Table']] = relationship(
        'Table',
        secondary='booking_tables',
        back_populates='bookings',
        cascade='save-update, merge',
        lazy='selectin',
    )
    time_slots: Mapped[List['TimeSlot']] = relationship(
        'TimeSlot',
        secondary='booking_time_slots',
        back_populates='bookings',
        cascade='save-update, merge',
        lazy='selectin',
    )

    __table_args__ = (
        CheckConstraint(
            f'guest_number >= {Constants.MIN_GUEST_NUMBER} AND '
            f'guest_number <= {Constants.MAX_GUEST_NUMBER}',
            name='check_guest_number_range',
        ),
    )

    def __str__(self):
        return f'Boooking for cafe №{self.cafe_id} on {self.booking_date}.'
