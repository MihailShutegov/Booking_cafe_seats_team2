from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CRUDBase:
    """Базовый CRUD класс для всех моделей проекта."""

    def __init__(self, model) -> None:
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ):
        """Получить объект по ID."""
        db_obj = await session.execute(
            select(self.model).where(self.model.id == obj_id),
        )
        return db_obj.scalar_one_or_none()

    async def get_by_attribute(
        self,
        attr_name: str,
        attr_value: str,
        session: AsyncSession,
    ):
        """Получить объект по атрибуту."""
        db_obj = await session.execute(
            select(self.model).where(
                getattr(self.model, attr_name) == attr_value,
            ),
        )
        return db_obj.scalar_one_or_none()

    async def get_multi(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
    ):
        """Получить список объектов с пагинацией."""
        db_objs = await session.execute(
            select(self.model).offset(skip).limit(limit),
        )
        return db_objs.scalars().all()

    async def create(
        self,
        obj_in,
        session: AsyncSession,
    ):
        """Создать объект."""
        obj_in_data = obj_in.dict()
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db_obj,
        obj_in,
        session: AsyncSession,
    ):
        """Обновить объект."""
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.dict(exclude_unset=True)
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
        self,
        obj_id: int,
        session: AsyncSession,
    ):
        """Удалить объект по ID."""
        db_obj = await self.get(obj_id, session)
        if db_obj:
            await session.delete(db_obj)
            await session.commit()
        return db_obj

    async def refresh(
        self,
        db_obj,
        session: AsyncSession,
    ):
        """Обновить объект в сессии."""
        await session.refresh(db_obj)
        return db_obj

    async def update_multi(
        self,
        db_objs,
        session: AsyncSession,
    ):
        """Обновить несколько объектов."""
        for db_obj in db_objs:
            session.add(db_obj)
        await session.commit()
        for db_obj in db_objs:
            await session.refresh(db_obj)
        return db_objs
