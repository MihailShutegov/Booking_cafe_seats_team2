from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.actions import Action


class CRUDAction(CRUDBase):
    """CRUD класс для операций с акциями."""

    def __init__(self) -> None:
        """Инициализация CRUD акций."""
        super().__init__(Action)

    async def get_active_actions(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Action]:
        """Получить активные акции, возможно отфильтрованные по cafe_id."""
        query = select(self.model).where(self.model.is_active.is_(True))

        if cafe_id is not None:
            query = query.where(self.model.cafes_id.contains([cafe_id]))

        result = await session.execute(query)
        return result.scalars().all()

    async def get_all_actions(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Action]:
        """Получить все акции, возможно отфильтрованные по cafe_id."""
        query = select(self.model)

        if cafe_id is not None:
            query = query.where(self.model.cafes_id.contains([cafe_id]))

        result = await session.execute(query)
        return result.scalars().all()

    async def remove(self, db_obj: Action, session: AsyncSession) -> None:
        """Удалить акцию."""
        await session.delete(db_obj)
        await session.commit()


action_crud = CRUDAction()
