from datetime import date
from typing import List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import Messages
from app.crud.base import CRUDBase
from app.models.associations import booking_time_slots
from app.models.booking import Booking, BookingStatus
from app.models.table import Table as CafeTable
from app.models.time_slot import TimeSlot
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingUpdate


class CRUDBooking(CRUDBase):
    """CRUD операции для модели Booking."""

    def __init__(self) -> None:
        super().__init__(Booking)

    async def get_booking_with_details(
        self,
        booking_id: int,
        session: AsyncSession,
    ) -> Optional[Booking]:
        """Получение бронирования со всеми связанными данными."""
        result = await session.execute(
            select(self.model)
            .where(self.model.id == booking_id)
            .options(
                selectinload(self.model.user),
                selectinload(self.model.cafe),
                selectinload(self.model.tables),
                selectinload(self.model.time_slots),
            ),
        )
        return result.scalar_one_or_none()

    async def get_multi_with_details(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        cafe_id: Optional[int] = None,
        managed_cafe_ids: Optional[List[int]] = None,
        active_only: bool = False,
    ) -> List[Booking]:
        """Получение списка бронирований с фильтрацией и связанными данными."""
        query = (
            select(self.model)
            .options(
                selectinload(self.model.user),
                selectinload(self.model.cafe),
                selectinload(self.model.tables),
                selectinload(self.model.time_slots),
            )
            .order_by(
                self.model.booking_date.desc(), self.model.created_at.desc(),
            )
        )

        if user_id is not None:
            query = query.where(self.model.user_id == user_id)
        if cafe_id is not None:
            query = query.where(self.model.cafe_id == cafe_id)
        if managed_cafe_ids is not None:
            if not managed_cafe_ids:
                return []
            query = query.where(self.model.cafe_id.in_(managed_cafe_ids))

        if active_only:
            query = query.where(
                self.model.booking_date >= date.today(),
                self.model.status == BookingStatus.BOOKING,
            )

        query = query.offset(skip).limit(limit)

        result = await session.execute(query)
        return result.scalars().all()

    async def create_booking(
        self,
        obj_in: BookingCreate,
        user: User,
        session: AsyncSession,
    ) -> Tuple[Optional[Booking], Optional[str]]:
        """Создание нового бронирования с бизнес-проверками."""
        # 1. Проверка на пересечение слотов для данного пользователя
        overlap = await self.check_user_booking_overlap(
            user_id=user.id,
            booking_date=obj_in.booking_date,
            slot_ids=obj_in.slot_ids,
            session=session,
        )
        if overlap:
            return None, Messages.BOOKING_OVERLAP_USER_MSG

        # 2. Проверка, что столы принадлежат указанному кафе
        tables_query = await session.execute(
            select(CafeTable).where(CafeTable.id.in_(obj_in.table_ids)),
        )
        tables = tables_query.scalars().all()
        if len(tables) != len(obj_in.table_ids) or any(
            t.cafe_id != obj_in.cafe_id for t in tables
        ):
            return None, Messages.TABLES_NOT_FOUND_OR_WRONG_CAFE_MSG

        # 3. Проверка, что слоты принадлежат указанному кафе
        slots_query = await session.execute(
            select(TimeSlot).where(TimeSlot.id.in_(obj_in.slot_ids)),
        )
        slots = slots_query.scalars().all()
        if len(slots) != len(obj_in.slot_ids) or any(
            s.cafe_id != obj_in.cafe_id for s in slots
        ):
            return None, Messages.SLOTS_NOT_FOUND_OR_WRONG_CAFE_MSG

        # 4. Создание объекта
        booking_data = obj_in.model_dump(exclude={'table_ids', 'slot_ids'})
        db_obj = self.model(**booking_data, user_id=user.id)
        db_obj.tables = tables
        db_obj.time_slots = slots

        session.add(db_obj)
        await session.commit()
        await session.refresh(
            db_obj, ['user', 'cafe', 'tables', 'time_slots'],
        )
        return db_obj, None

    async def check_user_booking_overlap(
        self,
        user_id: int,
        booking_date: date,
        slot_ids: list[int],
        session: AsyncSession,
        exclude_booking_id: Optional[int] = None,
    ) -> bool:
        """Проверяет, есть ли у пользователя пересекающиеся бронирования.

        Использует SELECT FOR UPDATE для предотвращения race conditions.
        """
        try:
            query = (
                select(Booking.id)
                .join(booking_time_slots)
                .where(
                    Booking.user_id == user_id,
                    Booking.booking_date == booking_date,
                    Booking.status.in_(
                        [BookingStatus.BOOKING, BookingStatus.ACTIVE],
                    ),
                    booking_time_slots.c.time_slot_id.in_(slot_ids),
                )
                .with_for_update(nowait=True)  # Блокировка строк от обновления
            )
            if exclude_booking_id:
                query = query.where(Booking.id != exclude_booking_id)

            existing_booking = await session.execute(query.limit(1))
            return existing_booking.scalar_one_or_none() is not None
        except OperationalError:
            # Исключение возникает, если nowait=True и строки заблокированы
            # другим процессом. Это указывает на гонку запросов.
            return True

    async def update(
        self,
        db_obj: Booking,
        obj_in: BookingUpdate,
        session: AsyncSession,
    ) -> Booking:
        """Обновляет бронирование с обработкой связей M2M."""
        update_data = obj_in.model_dump(exclude_unset=True)

        if 'table_ids' in update_data:
            tables_query = await session.execute(
                select(CafeTable).where(
                    CafeTable.id.in_(update_data['table_ids']),
                ),
            )
            db_obj.tables = tables_query.scalars().all()
            del update_data['table_ids']

        if 'slot_ids' in update_data:
            slots_query = await session.execute(
                select(TimeSlot).where(
                    TimeSlot.id.in_(update_data['slot_ids']),
                ),
            )
            db_obj.time_slots = slots_query.scalars().all()
            del update_data['slot_ids']

        # Вызываем родительский метод update для остальных полей
        return await super().update(db_obj, obj_in, session)


booking_crud = CRUDBooking()
