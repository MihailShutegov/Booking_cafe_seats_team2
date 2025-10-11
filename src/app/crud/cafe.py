from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.cafe import Cafe


class CafeCRUD:
    """CRUD-операции для модели Cafe."""

    async def get(self, db: AsyncSession, cafe_id: int) -> Optional[Cafe]:
        """Получить кафе по ID."""
        result = await db.execute(select(Cafe).where(Cafe.id == cafe_id))
        return result.scalar_one_or_none()


# Экземпляр для импорта
cafe_crud = CafeCRUD()
