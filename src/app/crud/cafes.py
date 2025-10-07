from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.cafe import Cafe


class CRUDCafes(CRUDBase):
    """CRUD класс для операций с кафе."""

    def __init__(self) -> None:
        """Инициализация CRUD кафе."""
        super().__init__(Cafe)

    async def get_all_cafes(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Cafe]:
        """Получить все кафе."""
        query = select(self.model).where(self.model.is_active.is_(True))

        result = await session.execute(query)
        return result.scalars().all()

    async def remove(
        self,
        db_obj: Cafe,
        session: AsyncSession
    ) -> None:
        """Удалить кафе (деактивировать)."""
        db_obj.is_active == False
        await session.commit()


cafes_crud = CRUDCafes()
