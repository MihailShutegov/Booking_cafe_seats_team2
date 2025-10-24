from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.action import Action
from app.models.cafe import Cafe


class CRUDAction(CRUDBase):
    """CRUD класс для операций с акциями."""

    def __init__(self) -> None:
        """Инициализация CRUD акций."""
        super().__init__(Action)

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ) -> Optional[Action]:
        """Получить акцию по ID с загруженными relationships."""
        result = await session.execute(
            select(self.model)
            .where(self.model.id == obj_id)
            .options(selectinload(self.model.cafes)),
        )
        return result.scalar_one_or_none()

    async def get_action_by_photo_id(
        self,
        session: AsyncSession,
        photo_id: UUID,
    ) -> Optional[Action]:
        """Получить акцию по photo_id."""
        result = await session.execute(
            select(self.model).where(self.model.photo_id == photo_id),
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        obj_in,
        session: AsyncSession,
    ) -> Action:
        """Создать акцию с привязкой к кафе."""
        obj_in_data = obj_in.dict()
        cafes_ids = obj_in_data.pop('cafes_id', [])

        # Создаем акцию без cafes_id
        db_obj = self.model(**obj_in_data)

        # Загружаем кафе по ID
        if cafes_ids:
            cafes_result = await session.execute(
                select(Cafe).where(Cafe.id.in_(cafes_ids)),
            )
            cafes = cafes_result.scalars().all()
            db_obj.cafes = list(cafes)

        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)

        # Получаем объект заново с загруженными relationships
        return await self.get(db_obj.id, session)

    async def update(
        self,
        db_obj: Action,
        obj_in,
        session: AsyncSession,
    ) -> Action:
        """Обновить акцию с привязкой к кафе."""
        update_data = obj_in.dict(exclude_unset=True)
        cafes_ids = update_data.pop('cafes_id', None)

        # Обновляем простые поля
        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        # Обновляем связь с кафе, если передан cafes_id
        if cafes_ids is not None:
            cafes_result = await session.execute(
                select(Cafe).where(Cafe.id.in_(cafes_ids)),
            )
            cafes = cafes_result.scalars().all()
            db_obj.cafes = list(cafes)

        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)

        # Получаем объект заново с загруженными relationships
        return await self.get(db_obj.id, session)

    async def get_active_actions(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Action]:
        """Получить активные акции, возможно отфильтрованные по cafe_id."""
        query = select(self.model).where(self.model.is_active.is_(True))
        query = query.options(selectinload(self.model.cafes))

        if cafe_id is not None:
            # Фильтруем через relationship
            query = query.join(self.model.cafes).where(Cafe.id == cafe_id)

        result = await session.execute(query)
        return result.scalars().unique().all()

    async def get_all_actions(
        self,
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Action]:
        """Получить все акции, возможно отфильтрованные по cafe_id."""
        query = select(self.model)
        query = query.options(selectinload(self.model.cafes))

        if cafe_id is not None:
            # Фильтруем через relationship
            query = query.join(self.model.cafes).where(Cafe.id == cafe_id)

        result = await session.execute(query)
        return result.scalars().unique().all()

    async def remove(self, db_obj: Action, session: AsyncSession) -> None:
        """Удалить акцию."""
        await session.delete(db_obj)
        await session.commit()


action_crud = CRUDAction()
