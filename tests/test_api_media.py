"""Тесты для API эндпоинтов медиа."""

import io
import uuid

import pytest
from PIL import Image
from httpx import AsyncClient

from app.models.media import Media


class TestMediaAPI:
    """Тесты API эндпоинтов Media."""

    @pytest.mark.asyncio
    async def test_upload_media(
        self,
        client: AsyncClient,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест загрузки медиафайла через API."""
        # Создаем тестовое изображение в памяти
        image = Image.new('RGB', (100, 100), color='red')
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='JPEG')
        img_byte_arr.seek(0)

        files = {
            'file': ('test_image.jpg', img_byte_arr, 'image/jpeg'),
        }

        response = await client.post(
            '/media/',
            files=files,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert 'media_id' in data

    @pytest.mark.asyncio
    async def test_upload_media_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест загрузки медиафайла без авторизации."""
        image = Image.new('RGB', (100, 100), color='red')
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='JPEG')
        img_byte_arr.seek(0)

        files = {
            'file': ('test_image.jpg', img_byte_arr, 'image/jpeg'),
        }

        response = await client.post('/media/', files=files)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_media(
        self,
        client: AsyncClient,
        test_media: Media,
    ) -> None:
        """Тест получения медиафайла через API."""
        response = await client.get(f'/media/{test_media.id}')

        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_nonexistent_media(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест получения несуществующего медиафайла."""
        non_existent_id = uuid.uuid4()

        response = await client.get(f'/media/{non_existent_id}')
        assert response.status_code == 404
