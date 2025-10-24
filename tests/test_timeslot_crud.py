"""Тесты для CRUD операций с временными слотами."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.timeslot import timeslot_crud
from app.models.cafe import Cafe
from app.models.time_slot import TimeSlot
from app.models.user import User
from app.schemas.timeslot import TimeSlotCreate, TimeSlotUpdate


class TestTimeSlotCRUD:
    """Тесты CRUD операций Timeslot."""

    @pytest.mark.asyncio
    async def test_create_timeslot(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест создании временного слота."""
        timeslot_data = TimeSlotCreate(
            start_time='13:00:00',
            end_time='14:00:00',
            description='timeslot description',
            cafe_id=test_cafe.id,
        )
        timeslot = await timeslot_crud.create_timeslot(
            obj_in=timeslot_data,
            session=db_session,
        )
        assert timeslot.id is not None
        assert isinstance(timeslot.id, int)
        assert timeslot.description == timeslot_data.description
        assert timeslot.start_time == timeslot_data.start_time
        assert timeslot.end_time == timeslot_data.end_time
        assert timeslot.cafe_id == test_cafe.id

    @pytest.mark.asyncio
    async def test_get_timeslot(
        self,
        db_session: AsyncSession,
        test_timeslot: TimeSlot,
        regular_user: User,
    ) -> None:
        """Тест получения слота по ID."""
        timeslot = await timeslot_crud.get_slot_by_id(
            session=db_session,
            user=regular_user,
            slot_id=test_timeslot.id,
            show_all=False,
        )
        assert timeslot is not None
        assert timeslot.id == test_timeslot.id
        assert timeslot.description == test_timeslot.description
        assert timeslot.start_time == test_timeslot.start_time
        assert timeslot.end_time == test_timeslot.end_time
        assert timeslot.cafe_id == test_timeslot.cafe_id

    @pytest.mark.asyncio
    async def test_get_nonexistent_timeslot(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения несуществующего слота."""
        timeslot = await timeslot_crud.get_slot_by_id(
            session=db_session,
            user=regular_user,
            slot_id=777,
            show_all=False,
        )
        assert timeslot is None

    @pytest.mark.asyncio
    async def test_get_multiple_timeslot(
        self,
        db_session: AsyncSession,
        test_timeslot: TimeSlot,
        test_timeslot_for_overloop_check: TimeSlot,
        test_cafe: Cafe,
        admin_user: User,
    ) -> None:
        """Тест получения нескольких слотов."""
        timeslots = await timeslot_crud.get_all_slots(
            session=db_session,
            user=admin_user,
            cafe_id=test_cafe.id,
            show_all=True,
        )
        assert len(timeslots) == 2
        assert isinstance(timeslots[0], TimeSlot)
        assert isinstance(timeslots[1], TimeSlot)
        assert timeslots[0].description in (
            test_timeslot.description,
            test_timeslot_for_overloop_check.description,
        )
        assert timeslots[1].description in (
            test_timeslot.description,
            test_timeslot_for_overloop_check.description,
        )

    @pytest.mark.asyncio
    async def test_update_timeslot(
        self,
        db_session: AsyncSession,
        test_timeslot: TimeSlot,
    ) -> None:
        """Тест обновления временного слота."""
        update_data = TimeSlotUpdate(
            description='Updated description',
            is_active=False,
        )
        updated_timeslot = await timeslot_crud.update_timeslot(
            db_obj=test_timeslot,
            obj_in=update_data,
            session=db_session,
        )
        assert updated_timeslot.description == update_data.description
        assert updated_timeslot.is_active is False

    @pytest.mark.asyncio
    async def test_get_active_timeslots_only(
        self,
        db_session: AsyncSession,
        test_timeslot: TimeSlot,
        test_timeslot_for_overloop_check: TimeSlot,
        test_cafe: Cafe,
        regular_user: User,
    ) -> None:
        """Тест на то что обычный пользователь может получить только
        активные временные слоты.
        """
        await timeslot_crud.update_timeslot(
            db_obj=test_timeslot_for_overloop_check,
            obj_in=TimeSlotUpdate(is_active=False),
            session=db_session,
        )
        active_timeslots = await timeslot_crud.get_all_slots(
            session=db_session,
            user=regular_user,
            cafe_id=test_cafe.id,
            show_all=True,
        )
        assert len(active_timeslots) == 1
