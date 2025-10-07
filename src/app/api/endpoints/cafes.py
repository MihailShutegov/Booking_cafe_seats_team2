from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import admin_or_manager, current_user, current_administrator
from app.crud.cafes import cafes_crud
from app.models.user import User, UserRole
from app.schemas.cafe import CafeBase, CafeCreate, CafeInfo, CafeUpdate

router = APIRouter()


@router.get(
    '/',
    response_model=List[CafeInfo],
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
    #cafe_id: Optional[int] = Query(
    #    None,
    #    description=Descriptions.CAFE_ID_DESCRIPTION,
    #),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[CafeInfo]:
    """Получить список кафе. Только для авторизованных пользователей."""
    try:
        #if user.role in [UserRole.ADMIN, UserRole.MANAGER]:
        #    return await cafes_crud.get_all_cafes(session)
        return await cafes_crud.get_all_cafes(session)

    except Exception:
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=Messages.VALIDATION_ERROR_MSG,
        )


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
    cafe_create: CafeBase,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_administrator),
) -> CafeInfo:
    """Создать новое кафе. Только для администраторов."""
    try:
        return await cafes_crud.create(cafe_create, session)

    except Exception as e:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
