import enum
from datetime import date
from typing import List

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    Enum,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.user import User


class BookingStatus(str, enum.Enum):
    """Статусы бронирования."""

    CONFIRMED = 'confirmed'
    CANCELLED = 'cancelle'
    COMPLETED = 'completed'


# --- Заглушки для связанных моделей ---

class Cafe(Base):
    """Заглушка модели Cafe."""

    __tablename__ = 'cafes'
    bookings: Mapped[List['Booking']] = relationship(back_populates='cafe')
    tables: Mapped[List['CafeTable']] = relationship(back_populates='cafe')
    time_slots: Mapped[List['TimeSlot']] = relationship(back_populates='cafe')


class CafeTable(Base):
    """Заглушка модели CafeTable."""

    __tablename__ = 'cafe_tables'
    cafe_id: Mapped[int] = mapped_column(ForeignKey('cafes.id'))
    cafe: Mapped['Cafe'] = relationship(back_populates='tables')
    bookings: Mapped[List['Booking']] = relationship(
        secondary='booking_tables', back_populates='tables',
    )


class TimeSlot(Base):
    """Заглушка модели TimeSlot."""

    __tablename__ = 'time_slots'
    cafe_id: Mapped[int] = mapped_column(ForeignKey('cafes.id'))
    cafe: Mapped['Cafe'] = relationship(back_populates='time_slots')
    bookings: Mapped[List['Booking']] = relationship(
        secondary='booking_slots', back_populates='slots',
    )

# --- конец заглушек ---


# Таблицы для связей M:N
booking_tables = Table(
    'booking_tables',
    Base.metadata,
    Column(
        'booking_id',
        Integer,
        ForeignKey('bookings.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'table_id',
        Integer,
        ForeignKey('cafe_tables.id', ondelete='RESTRICT'),
        primary_key=True,
    ),
)

booking_slots = Table(
    'booking_slots',
    Base.metadata,
    Column(
        'booking_id',
        Integer,
        ForeignKey('bookings.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'slot_id',
        Integer,
        ForeignKey('time_slots.id', ondelete='RESTRICT'),
        primary_key=True,
    ),
)


class Booking(Base):
    """Модель бронирования."""

    __tablename__ = 'bookings'

    user_id: Mapped[int] = mapped_column(ForeignKey(
        'users.id', ondelete='RESTRICT'))
    cafe_id: Mapped[int] = mapped_column(ForeignKey(
        'cafes.id', ondelete='RESTRICT'))
    guest_number: Mapped[int] = mapped_column(Integer, CheckConstraint(
        'guest_number > 0'))
    booking_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus, name='booking_status_enum'),
        default=BookingStatus.CONFIRMED,
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(String, nullable=True)

    # Связи
    user: Mapped['User'] = relationship(back_populates='bookings')
    cafe: Mapped['Cafe'] = relationship(back_populates='bookings')
    tables: Mapped[List['CafeTable']] = relationship(
        secondary=booking_tables, back_populates='bookings', lazy='selectin',
    )
    slots: Mapped[List['TimeSlot']] = relationship(
        secondary=booking_slots, back_populates='bookings', lazy='selectin',
    )

    def __repr__(self) -> str:
        return (
            f'<Booking id={self.id} user={self.user_id} '
            f'cafe={self.cafe_id}>')

# Не забыть добавить обратную связь в модель User в app/models/user.py:
# bookings: Mapped[List["Booking"]] = relationship(back_populates="user")
