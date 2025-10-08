import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.media import Media
from app.schemas.media import MediaCreate


class CRUDMedia(CRUDBase):
    """CRUD класс для операций с медиафайлами."""

    def __init__(self) -> None:
        """Инициализация CRUD медиафайлов."""
        super().__init__(Media)

    async def create_media(
        self,
        media_create: MediaCreate,
        session: AsyncSession,
    ) -> Media:
        """Создать запись о медиафайле."""
        db_media = Media(**media_create.model_dump())
        session.add(db_media)
        await session.commit()
        await session.refresh(db_media)
        return db_media

    async def get_by_id(
        self,
        media_id: uuid.UUID,
        session: AsyncSession,
    ) -> Optional[Media]:
        """Получить медиафайл по ID."""
        result = await session.execute(
            select(self.model).where(self.model.id == media_id),
        )
        return result.scalar_one_or_none()


media_crud = CRUDMedia()
