"""Тесты для CRUD операций с медиа."""

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.media import media_crud
from app.models.media import Media
from app.schemas.media import MediaCreate


class TestMediaCRUD:
    """Тесты CRUD операций Media."""

    @pytest.mark.asyncio
    async def test_create_media(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест создания медиафайла."""
        media_data = MediaCreate(
            image_path='/uploads/test.jpg',
        )

        media = await media_crud.create_media(media_data, db_session)

        assert media.id is not None
        assert media.image_path == '/uploads/test.jpg'
        assert isinstance(media.id, uuid.UUID)

    @pytest.mark.asyncio
    async def test_get_media(
        self,
        db_session: AsyncSession,
        test_media: Media,
    ) -> None:
        """Тест получения медиафайла по ID."""
        media = await media_crud.get(test_media.id, db_session)

        assert media is not None
        assert media.id == test_media.id
        assert media.image_path == test_media.image_path

    @pytest.mark.asyncio
    async def test_get_media_by_id(
        self,
        db_session: AsyncSession,
        test_media: Media,
    ) -> None:
        """Тест получения медиафайла методом get_by_id."""
        media = await media_crud.get_by_id(test_media.id, db_session)

        assert media is not None
        assert media.id == test_media.id

    @pytest.mark.asyncio
    async def test_get_nonexistent_media(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест получения несуществующего медиафайла."""
        non_existent_id = uuid.uuid4()
        media = await media_crud.get_by_id(non_existent_id, db_session)
        assert media is None
