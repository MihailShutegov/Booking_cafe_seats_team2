from datetime import time
from typing import TYPE_CHECKING, List

from sqlalchemy import CheckConstraint, ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Booking, Cafe


class TimeSlot(Base):
    __tablename__ = 'time_slots'

    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    description: Mapped[str] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=False,
    )
    cafe_id: Mapped[int] = mapped_column(
        ForeignKey('cafes.id', ondelete='RESTRICT'),
        nullable=False,
    )
    cafe: Mapped['Cafe'] = relationship(
        'Cafe', back_populates='time_slots',
        lazy='selectin',
    )
    bookings: Mapped[List['Booking']] = relationship(
        'Booking',
        secondary='booking_time_slots',
        back_populates='time_slots',
        cascade='save-update, merge',
        lazy='selectin',
    )

    __table_args__ = (
        CheckConstraint('end_time > start_time',
                        name='check_end_time_after_start'),
    )

    def __str__(self):
        return (
            f'Time Slot {self.start_time}-{self.end_time} '
            f'for cafe №{self.cafe_id}.'
        )
