from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.dish import Dish


class CRUDDish(CRUDBase):
    """CRUD класс для операций с блюдами."""

    def __init__(self) -> None:
        """Инициализация CRUD блюд."""
        super().__init__(Dish)

    async def get_active_dishes(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Dish]:
        """Получить активные блюда, возможно отфильтрованные по cafe_id."""
        query = select(self.model).where(
            self.model.is_active.is_(True),
        ).options(selectinload(self.model.cafes))

        if cafe_id is not None:
            query = query.join(self.model.cafes).where(
                self.model.cafes.any(id=cafe_id),
            )

        result = await session.execute(query)
        return result.scalars().unique().all()

    async def get_all_dishes(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Dish]:
        """Получить все блюда, возможно отфильтрованные по cafe_id."""
        query = select(self.model).options(
            selectinload(self.model.cafes),
        )

        if cafe_id is not None:
            query = query.join(self.model.cafes).where(
                self.model.cafes.any(id=cafe_id),
            )

        result = await session.execute(query)
        return result.scalars().unique().all()

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ):
        """Получить блюдо по ID с загруженными кафе."""
        result = await session.execute(
            select(self.model)
            .where(self.model.id == obj_id)
            .options(selectinload(self.model.cafes)),
        )
        return result.scalar_one_or_none()

    async def remove(self, db_obj: Dish, session: AsyncSession) -> None:
        """Удалить блюдо."""
        await session.delete(db_obj)
        await session.commit()


dish_crud = CRUDDish()
