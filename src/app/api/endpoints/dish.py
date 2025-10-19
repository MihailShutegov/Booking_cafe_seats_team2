from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session

# Импорты кеширования
from app.core.simple_cache import cache_get_response, invalidate_dishes_cache
from app.core.user import admin_or_manager, current_user
from app.crud.dish import dish_crud
from app.models.associations import cafe_dishes
from app.models.cafe import Cafe
from app.models.dish import Dish
from app.models.user import User, UserRole
from app.schemas.dish import DishCreate, DishInfo, DishUpdate

router = APIRouter()


@router.get(
    '/',
    response_model=List[DishInfo],
    summary=Descriptions.GET_DISHES_SUMMARY,
    description=Descriptions.GET_DISHES_DESCRIPTION,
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
async def get_dishes(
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
) -> List[DishInfo]:
    """Получить список блюд. Только для авторизованных пользователей."""

    async def fetch_dishes() -> List[Dish]:
        try:
            if user.role in [UserRole.ADMIN, UserRole.MANAGER] and show_all:
                return await dish_crud.get_all_dishes(session, cafe_id)
            return await dish_crud.get_active_dishes(session, cafe_id)
        except Exception:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.VALIDATION_ERROR_MSG,
            )

    # Кеширование
    cache_key = f'dishes:user_{user.id}:show_all_{show_all}:cafe_{cafe_id}'
    return await cache_get_response(cache_key, fetch_dishes)


@router.post(
    '/',
    response_model=DishInfo,
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.CREATE_DISH_SUMMARY,
    description=Descriptions.CREATE_DISH_DESCRIPTION,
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
async def create_dish(
    dish_create: DishCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> DishInfo:
    """Создать новое блюдо. Только для администраторов и менеджеров."""
    try:
        # Извлекаем cafes_id из схемы
        cafes_id = dish_create.cafes_id
        dish_data = dish_create.model_dump(exclude={'cafes_id'})

        # Создаём блюдо напрямую
        dish = Dish(**dish_data)
        session.add(dish)
        await session.flush()  # Получаем ID блюда

        # Загружаем кафе (для ответа) и связываем через таблицу
        # связей без доступа к relationship
        cafes_objs = []
        if cafes_id:
            result = await session.execute(
                select(Cafe).where(Cafe.id.in_(cafes_id)),
            )
            cafes_objs = result.scalars().all()

            values = [{
                'cafe_id': cid,
                'dish_id': dish.id,
            } for cid in cafes_id]
            if values:
                await session.execute(insert(cafe_dishes).values(values))
        # Готовим ответ БЕЗ дополнительных обращений к БД
        await session.flush()
        response = {
            'id': dish.id,
            'name': dish.name,
            'description': dish.description,
            'price': float(dish.price),
            'photo_id': dish.photo_id,
            'cafes': [
                {
                    'id': c.id,
                    'name': c.name,
                    'address': c.address,
                    'phone': c.phone,
                    'description': c.description,
                    'photo_id': c.photo_id,
                }
                for c in cafes_objs
            ],
            'is_active': dish.is_active,
            'created_at': dish.created_at,
            'updated_at': dish.updated_at,
        }

        await session.commit()

        # Инвалидация кеша
        await invalidate_dishes_cache()

        return response

    except Exception as e:
        error_detail = str(e)
        if "check_price_positive" in error_detail:
            error_detail = "Цена блюда должна быть больше 0"
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=error_detail,
        )


@router.get(
    '/{dish_id}',
    response_model=DishInfo,
    summary=Descriptions.GET_DISH_BY_ID_SUMMARY,
    description=Descriptions.GET_DISH_BY_ID_DESCRIPTION,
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
async def get_dish_by_id(
    dish_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> DishInfo:
    """Получить блюдо по ID.

    Для админов/менеджеров - все блюда, для пользователей - только активные.
    """

    async def fetch_dish() -> Dish:
        dish = await dish_crud.get(dish_id, session)

        if dish is None:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Messages.DISH_NOT_FOUND_MSG,
            )

        # Обычные пользователи видят только активные блюда
        if user.role not in [
            UserRole.ADMIN, UserRole.MANAGER,
        ] and not dish.is_active:
            raise HTTPException(
                status_code=Constants.HTTP_404_NOT_FOUND,
                detail=Messages.DISH_NOT_AVAILABLE_MSG,
            )

        return dish

    # Кеширование
    cache_key = f'dish:{dish_id}:user_{user.id}'
    return await cache_get_response(cache_key, fetch_dish)


@router.patch(
    '/{dish_id}',
    response_model=DishInfo,
    summary=Descriptions.UPDATE_DISH_SUMMARY,
    description=Descriptions.UPDATE_DISH_DESCRIPTION,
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
async def update_dish(
    dish_id: int,
    dish_update: DishUpdate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> DishInfo:
    """Обновить блюдо по ID. Только для администраторов и менеджеров."""
    dish = await dish_crud.get(dish_id, session)

    if dish is None:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.DISH_NOT_FOUND_MSG,
        )

    try:
        # Обновляем основные поля без промежуточного commit
        data = dish_update.model_dump(exclude={'cafes_id'}, exclude_unset=True)
        for field, value in data.items():
            setattr(dish, field, value)

        # Готовим кафе для ответа и обновляем связи без доступа к relationship
        cafes_objs = None
        if dish_update.cafes_id is not None:
            cafes_id = dish_update.cafes_id
            # Пересобираем связи через таблицу many-to-many
            await session.execute(
                delete(cafe_dishes).where(cafe_dishes.c.dish_id == dish.id),
            )
            if cafes_id:
                await session.execute(
                    insert(cafe_dishes).values([
                        {
                            'cafe_id': cid,
                            'dish_id': dish.id,
                            } for cid in cafes_id
                    ]),
                )
            # Явно выбираем объекты кафе для ответа
            if cafes_id:
                result = await session.execute(
                    select(Cafe).where(Cafe.id.in_(cafes_id)),
                )
                cafes_objs = result.scalars().all()
            else:
                cafes_objs = []
        else:
            # Если cafes_id не прислали — загрузим связанные
            # кафе для ответа явным запросом
            result = await session.execute(
                select(Cafe).join(
                    cafe_dishes,
                    cafe_dishes.c.cafe_id == Cafe.id,
                    )
                .where(cafe_dishes.c.dish_id == dish.id),
            )
            cafes_objs = result.scalars().all()

        # Сериализуем ответ внутри активной сессии
        await session.flush()
        response = {
            'id': dish.id,
            'name': dish.name,
            'description': dish.description,
            'price': float(dish.price) if dish.price is not None else None,
            'photo_id': dish.photo_id,
            'cafes': [
                {
                    'id': c.id,
                    'name': c.name,
                    'address': c.address,
                    'phone': c.phone,
                    'description': c.description,
                    'photo_id': c.photo_id,
                }
                for c in cafes_objs
            ],
            'is_active': dish.is_active,
            'created_at': dish.created_at,
            'updated_at': dish.updated_at,
        }

        await session.commit()

        # Инвалидация кеша
        await invalidate_dishes_cache()

        return response

    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
