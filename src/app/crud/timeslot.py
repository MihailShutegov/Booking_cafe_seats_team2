from typing import List, Optional

from sqlalchemy import true, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models import TimeSlot, User


class CRUDTimeslot(CRUDBase):
    """CRUD класс для работы с объектами модели TimeSlot."""

    async def get_all_slots(
            self,
            session: AsyncSession,
            user: User,
            cafe_id: int,
            show_all: bool
    ) -> List[TimeSlot]:
        query = select(TimeSlot).where(TimeSlot.cafe_id == cafe_id)



timeslot_crud = CRUDTimeslot(TimeSlot)
