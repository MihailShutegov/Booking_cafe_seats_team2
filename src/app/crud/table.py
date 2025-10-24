from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.table import Table


class CRUDTable(CRUDBase):
    def __init__(self) -> None:
        super().__init__(Table)

    async def get_tables_by_cafe_id(
        self,
        session: AsyncSession,
        cafe_id: int,
        active_only: bool = True,
    ) -> List[Table]:
        query = (
            select(self.model)
            .options(selectinload(self.model.cafe))
            .where(self.model.cafe_id == cafe_id)
        )
        if active_only:
            query = query.where(self.model.is_active.is_(True))
        result = await session.execute(query)
        return result.scalars().all()

    async def get_multi_by_ids(
        self,
        db_obj_ids: List[int],
        session: AsyncSession,
    ) -> List[Table]:
        """Получить несколько столов по списку их ID."""
        if not db_obj_ids:
            return []
        # Используем set для удаления дубликатов ID перед запросом
        unique_ids = list(set(db_obj_ids))
        result = await session.execute(
            select(self.model).where(self.model.id.in_(unique_ids)),
        )
        return result.scalars().all()

    async def get_in_cafe(
        self,
        session: AsyncSession,
        cafe_id: int,
        table_id: int,
    ) -> Optional[Table]:
        result = await session.execute(
            select(self.model).options(selectinload(self.model.cafe)).where(
                self.model.id == table_id,
                self.model.cafe_id == cafe_id,
            ),
        )
        return result.scalar_one_or_none()

    async def create_in_cafe(
        self,
        session: AsyncSession,
        cafe_id: int,
        table_data: dict,
    ) -> Table:
        """Создать стол в кафе."""
        table_data['cafe_id'] = cafe_id
        db_obj = self.model(**table_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        # Загружаем связанные данные кафе
        await session.refresh(db_obj, ['cafe'])
        return db_obj


table_crud = CRUDTable()
