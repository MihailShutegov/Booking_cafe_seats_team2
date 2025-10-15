"""Тесты для схем валидации."""

import uuid

import pytest
from pydantic import ValidationError

from app.schemas.action import ActionCreate, ActionUpdate
from app.schemas.media import MediaCreate, MediaResponse


class TestActionSchemas:
    """Тесты для схем валидации Action."""

    def test_valid_action_create(self) -> None:
        """Тест валидных данных для создания акции."""
        data = {
            'description': 'Валидная акция',
            'cafes_id': [1, 2, 3],
            'photo_id': None,
        }

        action = ActionCreate(**data)
        assert action.description == data['description']
        assert action.cafes_id == data['cafes_id']

    def test_invalid_action_create_missing_description(self) -> None:
        """Тест невалидных данных - отсутствует описание."""
        data = {'cafes_id': [1, 2, 3]}

        with pytest.raises(ValidationError):
            ActionCreate(**data)

    def test_valid_action_update(self) -> None:
        """Тест валидных данных для обновления акции."""
        data = {'description': 'Обновленное описание'}

        action = ActionUpdate(**data)
        assert action.description == data['description']

    def test_action_update_partial(self) -> None:
        """Тест частичного обновления акции."""
        data = {'cafes_id': [4, 5]}

        action = ActionUpdate(**data)
        assert action.cafes_id == [4, 5]
        assert action.description is None


class TestMediaSchemas:
    """Тесты для схем валидации Media."""

    def test_valid_media_create(self) -> None:
        """Тест валидных данных для создания медиа."""
        data = {'image_path': '/uploads/test.jpg'}

        media = MediaCreate(**data)
        assert media.image_path == data['image_path']

    def test_valid_media_response(self) -> None:
        """Тест валидных данных для ответа медиа."""
        media_id = uuid.uuid4()
        data = {'media_id': media_id}

        media = MediaResponse(**data)
        assert media.media_id == media_id
