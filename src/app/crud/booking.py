from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.booking import (
    Booking,
    BookingStatus,
    CafeTable,
    TimeSlot,
    booking_slots,
)
from app.models.user import User
from app.schemas.booking import BookingCreate


class CRUDBooking(CRUDBase):
    """CRUD операции для модели Booking.

    Включает методы для создания бронирований с проверками
    и получения бронирований с деталями.
    """

    async def get_booking_with_details(
            self,
            booking_id: int,
            session: AsyncSession,
    ) -> Booking | None:
        """Получение бронирования со всеми связанными данными."""
        result = await session.execute(
            select(self.model)
            .where(self.model.id == booking_id)
            .options(
                selectinload(self.model.user),
                selectinload(self.model.cafe),
                selectinload(self.model.tables),
                selectinload(self.model.slots),
            ),
        )
        return result.scalar_one_or_none()

    async def get_multi_with_details(
        self,
        session: AsyncSession,
        *,
        user_id: int | None = None,
        cafe_id: int | None = None,
        managed_cafe_ids: list[int] | None = None,
        active_only: bool = False,
    ) -> list[Booking]:
        """Получение списка бронирований с фильтрацией и связанными данными."""
        query = select(self.model).options(
            selectinload(self.model.user),
            selectinload(self.model.cafe),
            selectinload(self.model.tables),
            selectinload(self.model.slots),
        ).order_by(
            self.model.booking_date.desc(), self.model.created_at.desc(),
        )

        # Применение фильтров
        if user_id is not None:
            query = query.where(self.model.user_id == user_id)
        if cafe_id is not None:
            query = query.where(self.model.cafe_id == cafe_id)
        if managed_cafe_ids is not None:
            if managed_cafe_ids:
                query = query.where(self.model.cafe_id.in_(managed_cafe_ids))
            else:
                return []

        if active_only:
            query = query.where(
                self.model.booking_date >= date.today(),
                self.model.status == BookingStatus.CONFIRMED,
            )

        result = await session.execute(query)
        return result.scalars().all()

    async def create_booking(
        self,
        obj_in: BookingCreate,
        user: User,
        session: AsyncSession,
    ) -> tuple[Booking | None, str | None]:
        """Создание нового бронирования с проверками."""
        # Проверка на пересечение слотов для данного пользователя
        overlap = await self.check_user_booking_overlap(
            user_id=user.id,
            booking_date=obj_in.booking_date,
            slot_ids=obj_in.slot_ids,
            session=session,
        )
        if overlap:
            return None, 'У вас уже есть бронирование на это время.'

        # Проверка, что столы и слоты принадлежат указанному кафе
        tables = (await session.execute(
            select(CafeTable).where(CafeTable.id.in_(obj_in.table_ids)),
        )).scalars().all()
        if (
            len(tables) != len(obj_in.table_ids) or any(
                t.cafe_id != obj_in.cafe_id for t in tables
            )
        ):
            return None, (
                'Один или несколько выбранных столов не найдены'
                ' или принадлежат другому кафе.'
            )

        slots = (await session.execute(
            select(TimeSlot).where(TimeSlot.id.in_(obj_in.slot_ids)),
        )).scalars().all()
        if (
            len(slots) != len(obj_in.slot_ids) or any(
                s.cafe_id != obj_in.cafe_id for s in slots
            )
        ):
            return None, (
                'Один или несколько выбранных слотов не найдены или'
                ' принадлежат другому кафе.'
            )

        # Создание объекта
        booking_data = obj_in.model_dump(exclude={'table_ids', 'slot_ids'})
        db_obj = self.model(**booking_data, user_id=user.id)
        db_obj.tables = tables
        db_obj.slots = slots

        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj, None

    async def check_user_booking_overlap(
        self,
        user_id: int,
        booking_date: date,
        slot_ids: list[int],
        session: AsyncSession,
        exclude_booking_id: int | None = None,
    ) -> bool:
        """Проверяет, есть ли у пользователя пересекающиеся бронирования."""
        query = (
            select(Booking.id)
            .join(booking_slots)
            .where(
                Booking.user_id == user_id,
                Booking.booking_date == booking_date,
                Booking.status != BookingStatus.CANCELLED,
                booking_slots.c.slot_id.in_(slot_ids),
            )
        )
        if exclude_booking_id:
            query = query.where(Booking.id != exclude_booking_id)

        existing_booking = await session.execute(query)
        return existing_booking.scalar_one_or_none() is not None


booking_crud = CRUDBooking(Booking)
