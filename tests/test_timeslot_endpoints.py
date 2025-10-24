"""Тесты для API эндпоинтов Временных слотов."""

from datetime import time

import pytest
from httpx import AsyncClient

from app.core.constants import Constants
from app.models.cafe import Cafe
from app.models.time_slot import TimeSlot


class TestTimeSlotEndpoints:
    """Тесты для API эндпоинтов TimeSlot."""

    @pytest.mark.asyncio
    async def test_create_timeslot(
        self,
        client: AsyncClient,
        auth_headers_admin: dict[str, str],
        test_cafe: Cafe,
    ) -> None:
        """Тест создания временного слота через API."""
        timeslot_data = {
            'start_time': '13:00:00',
            'end_time': '14:00:00',
            'description': 'timeslot description',
            'cafe_id': test_cafe.id,
        }
        response = await client.post(
            f'/cafe/{test_cafe.id}/time_slots',
            json=timeslot_data,
            headers=auth_headers_admin,
        )
        data = response.json()
        assert response.status_code == Constants.HTTP_200_OK
        assert 'id' in data
        assert data['description'] == timeslot_data['description']
        assert data['start_time'] == timeslot_data['start_time']
        assert data['end_time'] == timeslot_data['end_time']

    @pytest.mark.asyncio
    async def test_create_timeslot_unauthorized(
        self,
        client: AsyncClient,
        test_cafe: Cafe,
    ) -> None:
        """Тест создания временного слота без авторизации."""
        timeslot_data = {
            'start_time': '13:00:00',
            'end_time': '14:00:00',
            'description': 'timeslot description',
            'cafe_id': test_cafe.id,
        }
        response = await client.post(
            f'/cafe/{test_cafe.id}/time_slots',
            json=timeslot_data,
        )
        assert response.status_code == Constants.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_cant_create_overlooped_timeslot(
        self,
        client: AsyncClient,
        auth_headers_admin: dict[str, str],
        test_cafe: Cafe,
        test_timeslot: TimeSlot,
    ) -> None:
        """Тест невозможности создания слота пересекающегося с другим."""
        timeslot_data = {
            'start_time': '11:00:00',
            'end_time': '12:30:00',
            'description': 'overlooped timeslot description',
            'cafe_id': test_cafe.id,
        }
        response = await client.post(
            f'/cafe/{test_cafe.id}/time_slots',
            json=timeslot_data,
            headers=auth_headers_admin,
        )
        assert response.status_code == Constants.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_get_timeslot(
        self,
        client: AsyncClient,
        test_timeslot: TimeSlot,
        test_cafe: Cafe,
        auth_headers_regular: dict[str, str],
    ) -> None:
        """Тест получения слота авторизованным пользователем через API."""
        response = await client.get(
            f'/cafe/{test_cafe.id}/time_slots/{test_timeslot.id}',
            headers=auth_headers_regular,
        )
        assert response.status_code == Constants.HTTP_200_OK
        data = response.json()
        assert data['id'] == test_timeslot.id
        assert data['description'] == test_timeslot.description
        assert data['start_time'] == '12:00:00'
        assert data['end_time'] == '13:00:00'

    @pytest.mark.asyncio
    async def test_get_nonexistent_timeslot(
        self,
        client: AsyncClient,
        auth_headers_regular: dict[str, str],
        test_cafe: Cafe,
    ) -> None:
        """Тест получения несуществующего слота времени через API."""
        response = await client.get(
            f'/cafe/{test_cafe.id}/time_slots/777',
            headers=auth_headers_regular,
        )
        assert response.status_code == Constants.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_get_active_timeslots_list(
        self,
        client: AsyncClient,
        auth_headers_regular: dict[str, str],
        test_timeslot: TimeSlot,
        test_cafe: Cafe,
    ) -> None:
        """Тест получения списка слотов времени для обычного пользователя."""
        response = await client.get(
            f'/cafe/{test_cafe.id}/time_slots',
            headers=auth_headers_regular,
        )
        assert response.status_code == Constants.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1

    @pytest.mark.asyncio
    async def test_update_timeslot(
        self,
        client: AsyncClient,
        test_cafe: Cafe,
        test_timeslot: TimeSlot,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест обновления слота времени через API."""
        update_data = {
            'description': 'new description',
        }
        response = await client.patch(
            f'/cafe/{test_cafe.id}/time_slots/{test_timeslot.id}',
            json=update_data,
            headers=auth_headers_admin,
        )
        assert response.status_code == Constants.HTTP_200_OK
        data = response.json()
        assert data['description'] == update_data['description']

    @pytest.mark.asyncio
    async def test_cant_update_timeslot_with_overloop(
        self,
        client: AsyncClient,
        test_cafe: Cafe,
        test_timeslot: TimeSlot,
        test_timeslot_for_overloop_check: TimeSlot,
        auth_headers_admin: dict[str, str],
    ) -> None:
        """Тест обновления слота с недопустимым новым временем через API."""
        update_data = {
            'end_time': '14:30',
        }
        response = await client.patch(
            f'/cafe/{test_cafe.id}/time_slots/{test_timeslot.id}',
            json=update_data,
            headers=auth_headers_admin,
        )
        assert response.status_code == Constants.HTTP_422_UNPROCESSABLE_ENTITY
        assert test_timeslot.end_time == time(13, 0)
