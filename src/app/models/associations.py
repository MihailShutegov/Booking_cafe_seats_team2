from sqlalchemy import Column, ForeignKey, Integer, Table

from app.core.db import Base


cafe_managers = Table(
    'cafe_managers',
    Base.metadata,
    Column(
        'cafe_id',
        Integer,
        ForeignKey('cafes.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'user_id',
        Integer,
        ForeignKey('users.id', ondelete='CASCADE'),
        primary_key=True,
    ),
)

cafe_dishes = Table(
    'cafe_dishes',
    Base.metadata,
    Column(
        'cafe_id',
        Integer,
        ForeignKey('cafes.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'dish_id',
        Integer,
        ForeignKey('dishes.id', ondelete='CASCADE'),
        primary_key=True,
    ),
)

cafe_actions = Table(
    'cafe_actions',
    Base.metadata,
    Column(
        'cafe_id',
        Integer,
        ForeignKey('cafes.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'action_id',
        Integer,
        ForeignKey('actions.id', ondelete='CASCADE'),
        primary_key=True,
    ),
)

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
        ForeignKey('tables.id', ondelete='CASCADE'),
        primary_key=True,
    ),
)

booking_time_slots = Table(
    'booking_time_slots',
    Base.metadata,
    Column(
        'booking_id',
        Integer,
        ForeignKey('bookings.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    Column(
        'time_slot_id',
        Integer,
        ForeignKey('time_slots.id', ondelete='CASCADE'),
        primary_key=True,
    ),
)
