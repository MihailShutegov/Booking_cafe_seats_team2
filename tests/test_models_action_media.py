"""Тесты для моделей акций и медиа."""

import uuid

from app.models.action import Action
from app.models.media import Media


class TestActionModel:
    """Тесты модели Action."""

    def test_action_creation(self) -> None:
        """Тест создания объекта Action."""
        action = Action(
            description='Тестовая акция',
            cafes=[],
        )

        action.id = 1
        action.is_active = True

        assert action.description == 'Тестовая акция'
        assert action.cafes == []
        assert action.photo_id is None
        assert action.is_active is True

    def test_action_str_representation(self) -> None:
        """Тест строкового представления Action."""
        action = Action(description='Тестовая акция')
        action.id = 1

        assert str(action) == 'Action №1.'

    def test_action_with_photo(self) -> None:
        """Тест Action с привязанным медиафайлом."""
        media_id = uuid.uuid4()
        action = Action(
            description='Акция с фото',
            cafes=[],
            photo_id=media_id,
        )
        action.id = 1

        assert action.photo_id == media_id
        assert str(action) == 'Action №1.'


class TestMediaModel:
    """Тесты модели Media."""

    def test_media_creation(self) -> None:
        """Тест создания объекта Media."""
        media_id = uuid.uuid4()
        media = Media(
            image_path='/uploads/test.jpg',
        )
        media.id = media_id

        assert media.image_path == '/uploads/test.jpg'
        assert isinstance(media.id, uuid.UUID)

    def test_media_str_representation(self) -> None:
        """Тест строкового представления Media."""
        media_id = uuid.uuid4()
        media = Media(image_path='/uploads/test.jpg')
        media.id = media_id

        assert str(media) == f'An image with id: {media_id}.'
