from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    admin_or_manager_with_cafe_access,
    get_and_validate_cafe,
    managers_all_exist,
)
from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session

# Импорты кеширования
from app.core.simple_cache import cache_get_response, invalidate_cafes_cache
from app.core.user import admin_or_manager, current_administrator, current_user
from app.crud.cafes import cafes_crud
from app.crud.media import media_crud
from app.logging import get_logger
from app.models.cafe import Cafe
from app.models.user import User, UserRole
from app.schemas.cafe import CafeBase, CafeCreate, CafeInfo, CafeUpdate

router = APIRouter()
logger = get_logger('cafe_endpoints')


@router.get(
    '/',
    response_model=List[CafeInfo] | CafeInfo,
    summary=Descriptions.GET_CAFES,
    description=Descriptions.GET_CAFES,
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
async def get_cafes(
    show_all: bool = Query(
        True,
        description=Descriptions.CAFE_SHOW_ALL_DESCRIPTION,
    ),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Cafe] | Cafe:
    """Получить список кафе. Только для авторизованных пользователей."""

    async def fetch_cafes() -> List[Cafe]:
        try:
            if user.role in [UserRole.ADMIN, UserRole.MANAGER]:
                return await cafes_crud.get_all_cafes(show_all, session)
            return await cafes_crud.get_active_cafes(show_all, session)
        except Exception as e:
            logger.error(f'Unexpected error reaching cafes: {e}')
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.VALIDATION_ERROR_MSG,
            )

    # Кеширование
    cache_key = f"cafes:user_{user.id}:show_all_{show_all}"
    return await cache_get_response(cache_key, fetch_cafes)


@router.get(
    '/{cafe_id}',
    response_model=CafeInfo,
    summary=Descriptions.GET_CAFE_BY_ID_SUMMARY,
    description=Descriptions.GET_CAFE_BY_ID_DESCRIPTION,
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
async def get_cafe_by_id(
    cafe_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> CafeBase:
    """Получить кафе по ID. Только для авторизованных пользователей."""

    async def fetch_cafe() -> Cafe:
        cafe = await cafes_crud.get(cafe_id, session)

        if not cafe:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Descriptions.CAFE_NOT_FOUND_MSG,
            )

        if user.role == UserRole.USER and not cafe.is_active:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Descriptions.CAFE_NOT_FOUND_MSG,
            )

        return cafe

    # Кеширование
    cache_key = f"cafe:{cafe_id}:user_{user.id}"
    return await cache_get_response(cache_key, fetch_cafe)


@router.post(
    '/',
    response_model=CafeInfo,
    status_code=Constants.HTTP_201_CREATED,
    summary=Descriptions.CREATE_CAFE,
    description=Descriptions.CREATE_CAFE_DESCRIPTION,
    responses={
        Constants.HTTP_201_CREATED: {'description': 'Успешно'},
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
async def create_cafe(
    new_cafe: CafeCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_administrator),
) -> Cafe:
    """Создать новое кафе. Только для администраторов."""
    # Проверить существование media
    media = await media_crud.get_by_id(new_cafe.photo_id, session)
    if not media:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.MEDIA_WITH_ID_NOT_FOUND_MSG.format(
                media_id=new_cafe.photo_id,
            ),
        )
    try:
        cafe = await cafes_crud.create(new_cafe, session)

        # Инвалидация кеша
        await invalidate_cafes_cache()

        logger.info(f'User {user.id} created cafe: {cafe.id}')
        return cafe

    except Exception as e:
        logger.error(f'Unexpected error creating cafe: {e}')
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail='Ошибка создания кафе: проверьте запрос',
        )


@router.patch(
   '/{cafe_id}',
   response_model=CafeInfo,
   summary=Descriptions.UPDATE_CAFE_SUMMARY,
   description=Descriptions.UPDATE_CAFE_DESCRIPTION,
   responses={
       Constants.HTTP_201_CREATED: {'description': 'Успешно'},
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
async def update_cafe(
   cafe_id: int,
   cafe_update: CafeUpdate,
   session: AsyncSession = Depends(get_async_session),
   user: User = Depends(admin_or_manager),
) -> CafeInfo:
    """Обновить кафе по ID. Только для администраторов и менеджеров."""
    cafe = await cafes_crud.get(cafe_id, session)
    await get_and_validate_cafe(cafe_id, session, user)
    await admin_or_manager_with_cafe_access(cafe_id, session, user)
    await managers_all_exist(cafe_update.managers_id, session)
    # Проверить существование media, если обновляется photo_id
    if cafe_update.photo_id is not None:
        media = await media_crud.get_by_id(cafe_update.photo_id, session)
        if not media:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Messages.MEDIA_WITH_ID_NOT_FOUND_MSG.format(
                    media_id=cafe_update.photo_id,
                ),
            )
    logger.info(f'User {user.id} updated cafe: {cafe.id}')
    try:
        result = await cafes_crud.update(
            cafe,
            cafe_update,
            session,
        )

        # Инвалидация кеша
        await invalidate_cafes_cache()

        return result
    except Exception as e:
        logger.error(f'Unexpected error updating cafe: {e}')
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail='Ошибка обновления кафе: проверьте запрос',
        )


@router.delete(
    '/{cafe_id}',
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.DELETE_CAFE_SUMMARY,
    description=Descriptions.DELETE_CAFE_DESCRIPTION,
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
async def delete_cafe(
    cafe_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_administrator),
) -> dict:
    """Удалить кафе. Только для администраторов."""
    cafe = await cafes_crud.get(cafe_id, session)
    await get_and_validate_cafe(cafe_id, session, user)
    logger.info(f'User {user.id} deleted cafe: {cafe.id}')
    try:
        await cafes_crud.remove(cafe, session)

        # Инвалидация кеша
        await invalidate_cafes_cache()

        return {'message': Descriptions.CAFE_DELETED_MSG}

    except Exception as e:
        logger.error(f'Unexpected error deleting cafe: {e}')
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=Descriptions.DELETE_CAFE_ERROR,
        )
