from datetime import time
from typing import List, Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import true, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models import Cafe, TimeSlot, User
from app.models.user import UserRole


class CRUDTimeslot(CRUDBase):
    """CRUD класс для работы с объектами модели TimeSlot."""

    async def get_all_slots(
            self,
            session: AsyncSession,
            user: User,
            cafe_id: int,
            show_all: bool
    ) -> List[TimeSlot]:
        """Получение списка слотов с привязкой к ID кафе."""
        query = select(TimeSlot).where(
            TimeSlot.cafe_id == cafe_id).options(selectinload(TimeSlot.cafe))
        if user.role == UserRole.USER or not show_all:
            query = query.where(TimeSlot.is_active == true())
        result = await session.execute(query)
        return result.scalars().all()

    async def get_slot_by_id(
            self,
            session: AsyncSession,
            user: User,
            slot_id: int,
            show_all: bool
    ) -> TimeSlot:
        """Получение слота по ID."""
        query = select(TimeSlot).where(
            TimeSlot.id == slot_id).options(selectinload(TimeSlot.cafe))
        if user.role == UserRole.USER or not show_all:
            query = query.where(TimeSlot.is_active == true())
        result = await session.execute(query)
        return result.scalars().first()

    async def create_timeslot(
        self,
        obj_in,
        session: AsyncSession,
    ):
        """Создает объект TimeSlot.
        Возвращает созданный объект с загрузкой данных о связанном Cafe.
        """
        obj_in_data = obj_in.dict()
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        await session.refresh(db_obj, ['cafe'])
        return db_obj

    async def update_timeslot(
        self,
        db_obj,
        obj_in,
        session: AsyncSession,
    ):
        """
        Обновляет объект TimeSlot.
        Возвращает измененный объект с загрузкой данных о связанном Cafe.
        """
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.dict(exclude_unset=True)
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        await session.refresh(db_obj, ['cafe'])
        return db_obj

    async def get_cafe_by_id(
            self,
            session: AsyncSession,
            cafe_id: int
    ) -> Cafe:
        """Получение объекта Cafe по ID"""
        query = select(Cafe).where(Cafe.id == cafe_id)
        result = await session.execute(query)
        cafe = result.scalars().first()
        return cafe

    async def get_overlaped_slots(
            self,
            session: AsyncSession,
            cafe_id: int,
            start_time: time,
            end_time: time,
            exclude_slot_id: Optional[int] = None
    ) -> List[TimeSlot]:
        """Получение списка слотов с пересечениями с вводными данными."""
        query = select(TimeSlot).where(
            TimeSlot.cafe_id == cafe_id,
            TimeSlot.is_active == true(),
            TimeSlot.start_time < end_time,
            TimeSlot.end_time > start_time
        )
        if exclude_slot_id is not None:
            query = query.where(TimeSlot.id != exclude_slot_id)
        result = await session.execute(query)
        return result.scalars().all()


timeslot_crud = CRUDTimeslot(TimeSlot)
