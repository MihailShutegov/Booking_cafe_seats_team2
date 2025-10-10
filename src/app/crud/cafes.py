from typing import List, Optional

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
        session: AsyncSession,
        cafe_id: Optional[int] = None,
    ) -> List[Cafe]:
        """Получить все кафе."""
        query = select(self.model).where(self.model.is_active.is_(True))

        result = await session.execute(query)
        return result.scalars().all()

    async def create(
        self,
        obj_in,
        session: AsyncSession
    ) -> Cafe:
        """Создать кафе."""
        managers_id = obj_in.model_dump(include='managers_id').get('managers_id')
        obj_in_data = obj_in.model_dump(exclude='managers_id')
        print('obj_in_data:', obj_in_data, type(obj_in_data))
        db_obj_managers = (
            await session.scalars(
                select(User).where(User.id.in_(managers_id)),
            )
        ).all()
        print('db_obj_managers:', db_obj_managers, type(db_obj_managers))
        new_cafe = self.model(**obj_in_data)
        print('new_cafe:', new_cafe, type(new_cafe))
        new_cafe.managers = db_obj_managers
        print('new_cafe.managers:', new_cafe.managers, type(new_cafe.managers))
        session.add(new_cafe)
        print('new_cafe2:', new_cafe, type(new_cafe))
        await session.commit()
        #await session.refresh(new_cafe)
        print('new_cafe3:', new_cafe, type(new_cafe))
        return new_cafe
        

    async def remove(
        self,
        db_obj: Cafe,
        session: AsyncSession
    ) -> None:
        """Удалить кафе (деактивировать)."""
        db_obj.is_active == False
        await session.commit()


cafes_crud = CRUDCafes()
