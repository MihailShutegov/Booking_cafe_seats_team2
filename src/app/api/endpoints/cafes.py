from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import admin_or_manager, current_user, current_administrator
from app.crud.cafes import cafes_crud
from app.models.user import User, UserRole
from app.models.cafe import Cafe
from app.schemas.cafe import CafeBase, CafeCreate, CafeInfo, CafeUpdate, CafeShortInfo

router = APIRouter()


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
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Cafe] | Cafe:
    """Получить список кафе. Только для авторизованных пользователей."""
    try:
        if user.role in [UserRole.ADMIN, UserRole.MANAGER]:
            return await cafes_crud.get_all_cafes(show_all, session)
        return await cafes_crud.get_active_cafes(show_all, session)
    
    except Exception:
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=Messages.VALIDATION_ERROR_MSG,
        )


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


@router.post(
    '/',
    response_model=CafeInfo,
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.CREATE_CAFE,
    description=Descriptions.CREATE_CAFE_DESCRIPTION,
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
async def create_cafe(
    new_cafe: CafeCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_administrator),
) -> Cafe:
    """Создать новое кафе. Только для администраторов."""
    try:
        cafe = await cafes_crud.create(new_cafe, session)

    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return cafe


@router.patch(
   '/{cafe_id}',
   response_model=CafeInfo,
   summary=Descriptions.UPDATE_CAFE_SUMMARY,
   description=Descriptions.UPDATE_CAFE_DESCRIPTION,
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
async def update_cafe(
   cafe_id: int,
   cafe_update: CafeUpdate,
   session: AsyncSession = Depends(get_async_session),
   user: User = Depends(admin_or_manager),
) -> CafeInfo:
    """Обновить кафе по ID. Только для администраторов и менеджеров."""
    cafe = await cafes_crud.get(cafe_id, session)

    if not cafe:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Descriptions.CAFE_NOT_FOUND_MSG,
        )
    if user.role == 1:
        if (cafes_crud.check_manager_access(session, user, cafe_id)
           or cafe.is_active != cafe_update.is_active):
            raise HTTPException(
                status_code=Constants.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )
    try:
        return await cafes_crud.update(
            cafe,
            cafe_update,
            session,
        )
    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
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

    if not cafe:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Descriptions.CAFE_NOT_FOUND_MSG,
        )

    try:
        await cafes_crud.remove(cafe, session)
        return {'message': Descriptions.CAFE_DELETED_MSG}

    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
