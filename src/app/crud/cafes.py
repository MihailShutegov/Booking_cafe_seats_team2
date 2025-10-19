from typing import List

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.cafe import Cafe
from app.models.user import User


class CRUDCafes(CRUDBase):
    """CRUD класс для операций с кафе."""

    def __init__(self) -> None:
        """Инициализация CRUD кафе."""
        super().__init__(Cafe)

    async def get_all_cafes(
        self,
        show_all: bool,
        session: AsyncSession,
    ) -> List[Cafe] | Cafe:
        """Получить все кафе."""
        query = select(self.model)
        result = await session.execute(query)
        if show_all:
            return result.scalars().all()
        return result.scalars().first()

    async def get_active_cafes(
        self,
        show_all,
        session: AsyncSession,
    ) -> List[Cafe] | Cafe:
        """Получить активные кафе."""
        query = select(self.model).where(self.model.is_active.is_(True))
        result = await session.execute(query)
        if show_all:
            return result.scalars().all()
        return result.scalars().first()

    async def get_multi_by_ids(
        self,
        managers: List[int],
        session: AsyncSession,
    ):
        db_users = (
                await session.scalars(
                    select(User).where(User.id.in_(managers)),
                )
            ).all()
        return db_users

    async def check_manager_access(
        self,
        db: AsyncSession,
        user: User,
        cafe_id: int,
    ) -> bool:
        """Проверить, имеет ли менеджер доступ к указанному кафе."""
        query = select(Cafe).where(Cafe.id == cafe_id,
            Cafe.managers.any(User.id == user.id),
        )
        result = await db.execute(query)
        return result.scalar_one_or_none() is not None

    async def create(
        self,
        obj_in,
        session: AsyncSession,
    ) -> Cafe:
        """Создать кафе."""
        managers_id = obj_in.model_dump(
            include='managers_id',
        ).get('managers_id')
        obj_in_data = obj_in.model_dump(exclude='managers_id')
        db_obj_managers = (
            await session.scalars(
                select(User).where(User.id.in_(managers_id)),
            )
        ).all()

        new_cafe = self.model(**obj_in_data)
        new_cafe.managers = db_obj_managers
        session.add(new_cafe)
        await session.commit()
        return new_cafe

    async def update(
        self,
        db_obj,
        obj_in,
        session: AsyncSession,
    ) -> Cafe:
        """Изменить кафе."""
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.dict(exclude_unset=True, exclude='managers_id')
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        if obj_in.managers_id:
            upd_managers_id = obj_in.model_dump(
                include='managers_id',
            ).get('managers_id')
            upd_db_obj_managers = (
                await session.scalars(
                    select(User).where(User.id.in_(upd_managers_id)),
                )
            ).all()
            db_obj.managers = upd_db_obj_managers
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
        self,
        db_obj: Cafe,
        session: AsyncSession,
    ) -> Cafe:
        """Удалить кафе (деактивировать)."""
        db_obj.is_active = False
        await session.commit()
        return db_obj


cafes_crud = CRUDCafes()
