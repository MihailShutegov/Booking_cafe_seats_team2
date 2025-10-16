"""Тесты для API эндпоинтов акций."""

import pytest
from httpx import AsyncClient

from app.models.action import Action
from app.models.cafe import Cafe


class TestActionsAPI:
    """Тесты API эндпоинтов Action."""

    @pytest.mark.asyncio
    async def test_create_action(
        self,
        client: AsyncClient,
        auth_headers_admin: dict[str, str],
        test_cafe: Cafe,
    ) -> None:
        """Тест создания акции через API."""
        action_data = {
            'description': 'API тестовая акция',
            'cafes_id': [test_cafe.id],
            'photo_id': None,
        }

        response = await client.post(
            '/actions/',
            json=action_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['description'] == action_data['description']
        assert 'id' in data

    @pytest.mark.asyncio
    async def test_create_action_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест создания акции без авторизации."""
        action_data = {
            'description': 'API тестовая акция',
        }

        response = await client.post('/actions/', json=action_data)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_action(
        self,
        client: AsyncClient,
        test_action: Action,
        auth_headers_regular: dict[str, str],
    ) -> None:
        """Тест получения акции через API."""
        response = await client.get(
            f'/actions/{test_action.id}',
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_action.id
        assert data['description'] == test_action.description

    @pytest.mark.asyncio
    async def test_get_nonexistent_action(
        self,
        client: AsyncClient,
        auth_headers_regular: dict[str, str],
    ) -> None:
        """Тест получения несуществующей акции через API."""
        response = await client.get(
            '/actions/999',
            headers=auth_headers_regular,
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_actions_list_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict[str, str],
    ) -> None:
        """Тест получения списка акций для обычного пользователя."""
        response = await client.get(
            '/actions/',
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_actions_list_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест получения всех акций для администратора."""
        response = await client.get(
            '/actions/?show_all=true',
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_actions_with_cafe_filter(
        self,
        client: AsyncClient,
        auth_headers_regular: dict[str, str],
        test_cafe: Cafe,
    ) -> None:
        """Тест получения акций с фильтром по cafe_id."""
        response = await client.get(
            f'/actions/?cafe_id={test_cafe.id}',
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_update_action(
        self,
        client: AsyncClient,
        test_action: Action,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест обновления акции через API."""
        update_data = {
            'description': 'Обновленное описание',
        }

        response = await client.patch(
            f'/actions/{test_action.id}',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['description'] == update_data['description']

    @pytest.mark.asyncio
    async def test_delete_action(
        self,
        client: AsyncClient,
        test_action: Action,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест удаления акции через API."""
        response = await client.delete(
            f'/actions/{test_action.id}',
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        get_response = await client.get(
            f'/actions/{test_action.id}',
            headers=auth_headers_admin,
        )
        assert get_response.status_code == 404
