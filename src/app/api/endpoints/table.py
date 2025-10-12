from typing import List

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import current_user
from app.crud.cafes import cafes_crud
from app.crud.table import table_crud
from app.models.user import User, UserRole
from app.schemas.table import TableCreate, TableInfo, TableUpdate

router = APIRouter()


async def _check_manager_access_to_cafe(
    user: User, cafe_id: int, session: AsyncSession
) -> None:
    """Проверяет, имеет ли менеджер доступ к указанному кафе."""
    if user.role == UserRole.MANAGER:
        # Используем CRUD для проверки доступа
        has_access = await cafes_crud.check_manager_access(
            session, user, cafe_id
        )
        
        if not has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )


async def _get_and_validate_cafe(
    cafe_id: int,
    session: AsyncSession,
    user: User,
) -> None:
    """Проверяет существование кафе и доступ к нему."""
    cafe = await cafes_crud.get(session, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )
    await _check_manager_access_to_cafe(user, cafe_id, session)


async def admin_or_manager_with_cafe_access(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> User:
    """Зависимость: разрешает доступ только ADMIN/MANAGER с правами на кафе."""
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.ACCESS_DENIED_MSG,
        )
    await _get_and_validate_cafe(cafe_id, session, user)
    return user


@router.get(
    "/{cafe_id}/tables",
    response_model=List[TableInfo],
    summary=Descriptions.GET_TABLES_SUMMARY,
    description=Descriptions.GET_TABLES_DESCRIPTION,
    responses={
        status.HTTP_200_OK: {'description': 'Успешно'},
        status.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизованный пользователь'
        },
        status.HTTP_403_FORBIDDEN: {'description': 'Доступ к кафе запрещён'},
        status.HTTP_404_NOT_FOUND: {'description': 'Кафе не найдено'},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных'
        },
    },
)
async def list_cafe_tables(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    show_all: bool = Query(
        False,
        description=Descriptions.TABLE_SHOW_ALL_DESCRIPTION,
    ),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[TableInfo]:
    """Получить список столов кафе."""
    await _get_and_validate_cafe(cafe_id, session, user)

    active_only = True
    if show_all and user.role in [UserRole.ADMIN, UserRole.MANAGER]:
        active_only = False

    # Используем CRUD для получения столов
    return await table_crud.get_tables_by_cafe_id(
        session, cafe_id, active_only=active_only
    )


@router.post(
    "/{cafe_id}/tables",
    response_model=TableInfo,
    status_code=status.HTTP_201_CREATED,
    summary=Descriptions.CREATE_TABLE_SUMMARY,
    description=Descriptions.CREATE_TABLE_DESCRIPTION,
    responses={
        status.HTTP_201_CREATED: {'description': 'Стол успешно создан'},
        status.HTTP_400_BAD_REQUEST: {'description': 'Ошибка в параметрах запроса'},
        status.HTTP_401_UNAUTHORIZED: {'description': 'Неавторизованный пользователь'},
        status.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещён'},
        status.HTTP_404_NOT_FOUND: {'description': 'Кафе не найдено'},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Ошибка валидации данных'},
    },
)
async def create_cafe_table(
    table_create: TableCreate,
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager_with_cafe_access),
) -> TableInfo:
    """Создать стол в кафе. Доступно только ADMIN и MANAGER с правами на кафе."""
    # Используем CRUD для создания стола
    table_data = table_create.model_dump()
    return await table_crud.create_in_cafe(session, cafe_id, table_data)


@router.get(
    "/{cafe_id}/tables/{table_id}",
    response_model=TableInfo,
    summary=Descriptions.GET_TABLES_SUMMARY,
    description=Descriptions.GET_TABLES_DESCRIPTION,
    responses={
        status.HTTP_200_OK: {'description': 'Успешно'},
        status.HTTP_401_UNAUTHORIZED: {'description': 'Неавторизованный пользователь'},
        status.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещён'},
        status.HTTP_404_NOT_FOUND: {'description': 'Стол или кафе не найдено'},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Ошибка валидации данных'},
    },
)
async def get_cafe_table(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    table_id: int = Path(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> TableInfo:
    await _get_and_validate_cafe(cafe_id, session, user)

    # Используем CRUD для получения стола
    db_obj = await table_crud.get_in_cafe(session, cafe_id, table_id)
    
    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TABLE_NOT_FOUND_MSG,
        )

    if user.role == UserRole.USER and not db_obj.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TABLE_NOT_FOUND_MSG,
        )

    return db_obj


@router.patch(
    "/{cafe_id}/tables/{table_id}",
    response_model=TableInfo,
    summary=Descriptions.UPDATE_TABLE_SUMMARY,
    description=Descriptions.UPDATE_TABLE_DESCRIPTION,
    responses={
        status.HTTP_200_OK: {'description': 'Успешно'},
        status.HTTP_400_BAD_REQUEST: {'description': 'Ошибка в параметрах запроса'},
        status.HTTP_401_UNAUTHORIZED: {'description': 'Неавторизованный пользователь'},
        status.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещён'},
        status.HTTP_404_NOT_FOUND: {'description': 'Стол или кафе не найдено'},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Ошибка валидации данных'},
    },
)
async def update_cafe_table(
    table_update: TableUpdate,
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    table_id: int = Path(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager_with_cafe_access),
) -> TableInfo:
    """Обновить стол кафе. Доступно только ADMIN и MANAGER с правами на кафе."""
    # Используем CRUD для получения и обновления стола
    db_obj = await table_crud.get_in_cafe(session, cafe_id, table_id)
    
    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TABLE_NOT_FOUND_MSG,
        )

    # Используем базовый CRUD для обновления
    return await table_crud.update(db_obj, table_update, session)


@router.delete(
    "/{cafe_id}/tables/{table_id}",
    response_model=TableInfo,
    summary=Descriptions.DELETE_TABLE_SUMMARY,
    description=Descriptions.DELETE_TABLE_DESCRIPTION,
    responses={
        status.HTTP_200_OK: {'description': 'Стол успешно деактивирован'},
        status.HTTP_401_UNAUTHORIZED: {'description': 'Неавторизованный пользователь'},
        status.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещён'},
        status.HTTP_404_NOT_FOUND: {'description': 'Стол или кафе не найдено'},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Ошибка валидации данных'},
    },
)
async def delete_cafe_table(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    table_id: int = Path(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager_with_cafe_access),
) -> TableInfo:
    """Мягкое удаление (деактивация) стола. Доступно только ADMIN и MANAGER."""
    # Используем CRUD для получения стола
    db_obj = await table_crud.get_in_cafe(session, cafe_id, table_id)
    
    if db_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TABLE_NOT_FOUND_MSG,
        )

    # Используем базовый CRUD для деактивации
    from app.schemas.table import TableUpdate
    return await table_crud.update(
        db_obj, TableUpdate(is_active=False), session
    )
