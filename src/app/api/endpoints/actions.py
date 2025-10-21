from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import validate_action_photo_uniqueness
from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session

# Импорты кеширования
from app.core.simple_cache import cache_get_response, invalidate_actions_cache
from app.core.user import admin_or_manager, current_user
from app.crud.action import action_crud
from app.models.action import Action
from app.models.user import User, UserRole
from app.schemas.action import ActionCreate, ActionRead, ActionUpdate

router = APIRouter()


@router.get(
    '/',
    response_model=List[ActionRead],
    summary=Descriptions.GET_ACTIONS_SUMMARY,
    description=Descriptions.GET_ACTIONS_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def get_actions(
    show_all: bool = Query(
        False,
        description=Descriptions.SHOW_ALL_DESCRIPTION,
    ),
    cafe_id: Optional[int] = Query(
        None,
        description=Descriptions.CAFE_ID_DESCRIPTION,
    ),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[ActionRead]:
    """Получить список акций. Только для авторизованных пользователей."""

    async def fetch_actions() -> List[Action]:
        try:
            if user.role in [UserRole.ADMIN, UserRole.MANAGER] and show_all:
                return await action_crud.get_all_actions(session, cafe_id)
            return await action_crud.get_active_actions(session, cafe_id)
        except Exception:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.VALIDATION_ERROR_MSG,
            )

    # Кеширование
    cache_key = f'actions:user_{user.id}:show_all_{show_all}:cafe_{cafe_id}'
    return await cache_get_response(cache_key, fetch_actions)


@router.post(
    '/',
    response_model=ActionRead,
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.CREATE_ACTION_SUMMARY,
    description=Descriptions.CREATE_ACTION_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_400_BAD_REQUEST: {
            'description': 'Ошибка в параметрах запроса',
        },
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещен'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def create_action(
    action_create: ActionCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> ActionRead:
    """Создать новую акцию. Только для администраторов и менеджеров."""
    try:
        # Валидация уникальности фото
        await validate_action_photo_uniqueness(
            action_create.photo_id,
            session,
        )

        action = await action_crud.create(action_create, session)

        # Инвалидация кеша
        await invalidate_actions_cache()

        return action

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    '/{action_id}',
    response_model=ActionRead,
    summary=Descriptions.GET_ACTION_BY_ID_SUMMARY,
    description=Descriptions.GET_ACTION_BY_ID_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_400_BAD_REQUEST: {
            'description': 'Ошибка в параметрах запроса',
        },
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещен'},
        Constants.HTTP_404_NOT_FOUND: {'description': 'Данные не найдены'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def get_action_by_id(
    action_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> ActionRead:
    """Получить акцию по ID. Только для авторизованных пользователей."""

    async def fetch_action() -> Action:
        action = await action_crud.get(action_id, session)

        if not action:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Messages.ACTION_NOT_FOUND_MSG,
            )

        if user.role == UserRole.USER and not action.is_active:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Messages.ACTION_NOT_FOUND_MSG,
            )

        return action

    # Кеширование
    cache_key = f'action:{action_id}:user_{user.id}'
    return await cache_get_response(cache_key, fetch_action)


@router.patch(
    '/{action_id}',
    response_model=ActionRead,
    summary=Descriptions.UPDATE_ACTION_SUMMARY,
    description=Descriptions.UPDATE_ACTION_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_400_BAD_REQUEST: {
            'description': 'Ошибка в параметрах запроса',
        },
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещен'},
        Constants.HTTP_404_NOT_FOUND: {'description': 'Данные не найдены'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def update_action(
    action_id: int,
    action_update: ActionUpdate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> ActionRead:
    """Обновить акцию по ID. Только для администраторов и менеджеров."""
    action = await action_crud.get(action_id, session)

    if not action:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.ACTION_NOT_FOUND_MSG,
        )

    try:
        # Валидация уникальности фото при обновлении
        await validate_action_photo_uniqueness(
            action_update.photo_id,
            session,
            exclude_action_id=action_id,
        )

        result = await action_crud.update(
            action,
            action_update,
            session,
        )

        # Инвалидация кеша
        await invalidate_actions_cache()

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete(
    '/{action_id}',
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.DELETE_ACTION_SUMMARY,
    description=Descriptions.DELETE_ACTION_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещен'},
        Constants.HTTP_404_NOT_FOUND: {'description': 'Данные не найдены'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def delete_action(
    action_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> dict:
    """Удалить акцию. Только для администраторов и менеджеров."""
    action = await action_crud.get(action_id, session)

    if not action:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.ACTION_NOT_FOUND_MSG,
        )

    try:
        await action_crud.remove(action, session)

        # Инвалидация кеша
        await invalidate_actions_cache()

        return {'message': Messages.ACTION_DELETED_MSG}

    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
