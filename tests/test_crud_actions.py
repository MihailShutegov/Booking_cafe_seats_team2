"""Тесты для CRUD операций с акциями."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.action import action_crud
from app.models.action import Action
from app.models.cafe import Cafe
from app.schemas.action import ActionCreate, ActionUpdate


class TestActionCRUD:
    """Тесты CRUD операций Action."""

    @pytest.mark.asyncio
    async def test_create_action(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест создания акции."""
        action_data = ActionCreate(
            description='Новая акция',
            cafes_id=[test_cafe.id],
            photo_id=None,
        )

        action = await action_crud.create(action_data, db_session)

        assert action.id is not None
        assert action.description == 'Новая акция'
        # Проверяем, что связь с кафе установлена
        assert len(action.cafes) == 1
        assert action.cafes[0].id == test_cafe.id

    @pytest.mark.asyncio
    async def test_get_action(
        self,
        db_session: AsyncSession,
        test_action: Action,
    ) -> None:
        """Тест получения акции по ID."""
        action = await action_crud.get(test_action.id, db_session)

        assert action is not None
        assert action.id == test_action.id
        assert action.description == test_action.description

    @pytest.mark.asyncio
    async def test_get_nonexistent_action(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест получения несуществующей акции."""
        action = await action_crud.get(999, db_session)
        assert action is None

    @pytest.mark.asyncio
    async def test_get_multiple_actions(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест получения нескольких акций."""
        actions_data = [
            ActionCreate(description='Акция 1', cafes_id=[test_cafe.id]),
            ActionCreate(description='Акция 2', cafes_id=[test_cafe.id]),
        ]

        for action_data in actions_data:
            await action_crud.create(action_data, db_session)

        actions = await action_crud.get_all_actions(db_session)
        assert len(actions) >= 2

    @pytest.mark.asyncio
    async def test_update_action(
        self,
        db_session: AsyncSession,
        test_action: Action,
    ) -> None:
        """Тест обновления акции."""
        update_data = ActionUpdate(description='Обновленная акция')

        updated_action = await action_crud.update(
            test_action,
            update_data,
            db_session,
        )

        assert updated_action.description == 'Обновленная акция'
        assert updated_action.id == test_action.id

    @pytest.mark.asyncio
    async def test_get_active_actions(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест получения активных акций."""
        active_action = ActionCreate(
            description='Активная',
            cafes_id=[test_cafe.id],
        )
        inactive_action_data = ActionCreate(
            description='Неактивная',
            cafes_id=[test_cafe.id],
        )

        await action_crud.create(active_action, db_session)
        inactive_action = await action_crud.create(
            inactive_action_data,
            db_session,
        )

        # Делаем одну акцию неактивной
        await action_crud.update(
            inactive_action,
            ActionUpdate(is_active=False),
            db_session,
        )

        active_actions = await action_crud.get_active_actions(db_session)
        assert len(active_actions) >= 1
        for action in active_actions:
            assert action.is_active is True

    @pytest.mark.asyncio
    async def test_get_active_actions_with_cafe_filter(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест получения активных акций с фильтром по cafe_id."""
        action_data = ActionCreate(
            description='Акция для кафе',
            cafes_id=[test_cafe.id],
        )
        await action_crud.create(action_data, db_session)

        actions = await action_crud.get_active_actions(
            db_session,
            cafe_id=test_cafe.id,
        )

        # Должны найти хотя бы одну акцию для этого кафе
        assert len(actions) >= 1

    @pytest.mark.asyncio
    async def test_get_all_actions(
        self,
        db_session: AsyncSession,
        test_cafe: Cafe,
    ) -> None:
        """Тест получения всех акций (включая неактивные)."""
        active_action = ActionCreate(
            description='Активная',
            cafes_id=[test_cafe.id],
        )
        inactive_action_data = ActionCreate(
            description='Неактивная',
            cafes_id=[test_cafe.id],
        )

        await action_crud.create(active_action, db_session)
        inactive_action = await action_crud.create(
            inactive_action_data,
            db_session,
        )

        # Делаем одну акцию неактивной
        await action_crud.update(
            inactive_action,
            ActionUpdate(is_active=False),
            db_session,
        )

        all_actions = await action_crud.get_all_actions(db_session)
        assert len(all_actions) >= 2
