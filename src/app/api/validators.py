from datetime import time
from typing import TYPE_CHECKING, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Messages
from app.crud.timeslot import timeslot_crud

if TYPE_CHECKING:
    from app.crud.user import CRUDUser
    from app.models import TimeSlot, User


def validate_not_self_deletion(admin_id: int, target_id: int) -> None:
    """Валидация: администратор не может удалить сам себя.

    Args:
        admin_id: ID администратора
        target_id: ID пользователя для удаления

    Raises:
        HTTPException: Если admin_id == target_id

    """
    if admin_id == target_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.CANNOT_DELETE_SELF_MSG,
        )


async def validate_email_uniqueness(
    email: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности email.

    Args:
        email: Email для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если email уже существует

    """
    if not email:
        return

    existing_user = await user_crud.get_by_email(email, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError('Пользователь с таким email уже существует')


async def validate_username_uniqueness(
    username: str,
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности username.

    Args:
        username: Username для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если username уже существует

    """
    existing_user = await user_crud.get_by_username(username, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError('Пользователь с таким username уже существует')


async def validate_phone_uniqueness(
    phone: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности phone.

    Args:
        phone: Phone для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если phone уже существует

    """
    if not phone:
        return

    existing_user = await user_crud.get_by_attribute('phone', phone, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError(
            'Пользователь с таким номером телефона уже существует',
        )


async def validate_user_uniqueness(
    email: Optional[str],
    username: str,
    phone: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности всех полей пользователя.

    Args:
        email: Email для проверки
        username: Username для проверки
        phone: Phone для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если любое поле уже существует

    """
    await validate_email_uniqueness(
        email, session, user_crud, exclude_user_id,
    )
    await validate_username_uniqueness(
        username, session, user_crud, exclude_user_id,
    )
    await validate_phone_uniqueness(
        phone, session, user_crud, exclude_user_id,
    )


async def validate_cafe_exists(
    session: AsyncSession,
    cafe_id: int
) -> None:
    """Проверка существовария объекта Cafe по заданному ID"""
    cafe = await timeslot_crud.get_cafe_by_id(
        session=session,
        cafe_id=cafe_id
    )
    if cafe is None:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_EXISTS
        )


async def validate_timeslot(
    cafe_id: int,
    slot_id: int,
    show_all: bool,
    session: AsyncSession,
    user: 'User'
) -> 'TimeSlot':
    """
    Проверка существовария объекта TimeSlot по заданному ID.
    Проверка привязки объекта TimeSlot к заданному кафе.
    Возвращает объект TimeSlot для последующего использования в коде.
    (Для предотвращения дублирования запросов к БД.)
    """
    timeslot = await timeslot_crud.get_slot_by_id(
        slot_id=slot_id,
        show_all=show_all,
        user=user,
        session=session
    )
    if timeslot is None:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.TIMESLOT_NOT_EXISTS
        )
    if timeslot.cafe_id != cafe_id:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.TIMESLOT_INVALID_CAFE
        )
    return timeslot


async def validate_cafe_id_for_timeslot(
    path_cafe_id: int,
    schema_cafe_id: int
) -> None:
    """
    Проверяет, что пользователь корректно указывает cafe_id при создании
    или изменении объекта TimeSlot.
    """
    if path_cafe_id != schema_cafe_id:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.INVALID_CAFE_ID_IN_SCHEMA + f'{path_cafe_id}'
        )


async def validate_time_for_timeslot_update(
    start_time: time,
    end_time: time,
    new_start_time: time = None,
    new_end_time: time = None
) -> None:
    """
    Валидатор для проверки временных интервалов при попытке изменить время
    в объектах TimeSlot.
    """
    # Сценарий 1: Оба новых параметра переданы
    if new_start_time is not None and new_end_time is not None:
        if new_start_time >= new_end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG
            )
    # Сценарий 2: Передан только new_start_time
    elif new_start_time is not None and new_end_time is None:
        if new_start_time >= end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG
            )
    # Сценарий 3: Передан только new_end_time
    elif new_start_time is None and new_end_time is not None:
        if start_time >= new_end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG
            )
