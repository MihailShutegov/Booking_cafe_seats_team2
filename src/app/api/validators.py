from datetime import date, time
from typing import TYPE_CHECKING, List, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import current_user
from app.crud.action import action_crud
from app.crud.cafes import cafes_crud
from app.crud.table import table_crud
from app.crud.timeslot import timeslot_crud
from app.models.booking import Booking, BookingStatus
from app.models.user import User, UserRole

if TYPE_CHECKING:
    from app.crud.user import CRUDUser
    from app.models import TimeSlot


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


async def validate_action_photo_uniqueness(
    photo_id: Optional[UUID],
    session: AsyncSession,
    exclude_action_id: Optional[int] = None,
) -> None:
    """Валидация уникальности фото для акции.

    Args:
        photo_id: UUID фото для проверки
        session: Сессия БД
        exclude_action_id: ID акции для исключения из проверки (при обновлении)

    Raises:
        HTTPException: Если фото уже используется в другой акции

    """
    if not photo_id:
        return

    existing_action = await action_crud.get_action_by_photo_id(
        session,
        photo_id,
    )

    if existing_action and existing_action.id != exclude_action_id:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.ACTION_PHOTO_ALREADY_USED_MSG,
        )


async def check_manager_access_to_cafe(
    user: User, cafe_id: int, session: AsyncSession,
) -> None:
    """Проверяет, имеет ли менеджер доступ к указанному кафе.

    Args:
        user: Текущий пользователь
        cafe_id: ID кафе
        session: Сессия БД

    Raises:
        HTTPException: Если менеджер не имеет доступа к кафе

    """
    if user.role == UserRole.MANAGER:
        # Используем CRUD для проверки доступа
        has_access = await cafes_crud.check_manager_access(
            session, user, cafe_id,
        )

        if not has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )


async def validate_cafe(
    cafe_id: int,
    session: AsyncSession,
) -> None:
    """Проверяет существование кафе.

    Args:
        cafe_id: ID кафе
        session: Сессия БД

    Raises:
        HTTPException: Если кафе не найдено

    """
    cafe = await cafes_crud.get(cafe_id, session)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )


async def get_and_validate_cafe(
    cafe_id: int,
    session: AsyncSession,
    user: User,
) -> None:
    """Проверяет существование кафе и доступ к нему.

    Args:
        cafe_id: ID кафе
        session: Сессия БД
        user: Текущий пользователь

    Raises:
        HTTPException: Если кафе не найдено или доступ запрещен

    """
    await validate_cafe(cafe_id, session)
    await check_manager_access_to_cafe(user, cafe_id, session)


async def admin_or_manager_with_cafe_access(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> User:
    """Зависимость: разрешает доступ только ADMIN/MANAGER с правами на кафе.

    Args:
        cafe_id: ID кафе
        session: Сессия БД
        user: Текущий пользователь

    Returns:
        User: Текущий пользователь

    Raises:
        HTTPException: Если доступ запрещен

    """
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.ACCESS_DENIED_MSG,
        )
    await get_and_validate_cafe(cafe_id, session, user)
    return user


async def validate_cafe_exists(
    session: AsyncSession,
    cafe_id: int,
) -> None:
    """Проверка существовария объекта Cafe по заданному ID"""
    cafe = await timeslot_crud.get_cafe_by_id(
        session=session,
        cafe_id=cafe_id,
    )
    if cafe is None:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_EXISTS,
        )


async def validate_timeslot(
    cafe_id: int,
    slot_id: int,
    show_all: bool,
    session: AsyncSession,
    user: 'User',
) -> 'TimeSlot':
    """Проверка существовария объекта TimeSlot по заданному ID.
    Проверка привязки объекта TimeSlot к заданному кафе.
    Возвращает объект TimeSlot для последующего использования в коде.
    (Для предотвращения дублирования запросов к БД.)
    """
    timeslot = await timeslot_crud.get_slot_by_id(
        slot_id=slot_id,
        show_all=show_all,
        user=user,
        session=session,
    )
    if timeslot is None:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.TIMESLOT_NOT_EXISTS,
        )
    if timeslot.cafe_id != cafe_id:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.TIMESLOT_INVALID_CAFE,
        )
    return timeslot


async def validate_cafe_id_for_timeslot(
    path_cafe_id: int,
    schema_cafe_id: int,
) -> None:
    """Проверяет, что пользователь корректно указывает cafe_id при создании
    или изменении объекта TimeSlot.
    """
    if path_cafe_id != schema_cafe_id:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.INVALID_CAFE_ID_IN_SCHEMA + f'{path_cafe_id}',
        )


async def validate_time_for_timeslot_update(
    start_time: time,
    end_time: time,
    new_start_time: time = None,
    new_end_time: time = None,
) -> None:
    """Валидатор для проверки временных интервалов при попытке изменить время
    в объектах TimeSlot.
    """
    # Сценарий 1: Оба новых параметра переданы
    if new_start_time is not None and new_end_time is not None:
        if new_start_time >= new_end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG,
            )
    # Сценарий 2: Передан только new_start_time
    elif new_start_time is not None and new_end_time is None:
        if new_start_time >= end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG,
            )
    # Сценарий 3: Передан только new_end_time
    elif new_start_time is None and new_end_time is not None:
        if start_time >= new_end_time:
            raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG,
            )


async def validate_no_time_overlap(
    session: AsyncSession,
    cafe_id: int,
    start_time: time,
    end_time: time,
    exclude_slot_id: Optional[int] = None,
) -> None:
    """Проверяет при создании или изменении слота, что слот не имеет
    пересечений с уже существующими слотами.
    """
    overlaping_slots = await timeslot_crud.get_overlaped_slots(
        session=session,
        cafe_id=cafe_id,
        start_time=start_time,
        end_time=end_time,
        exclude_slot_id=exclude_slot_id,
    )
    if overlaping_slots:
        raise HTTPException(
                status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=Messages.INVALID_TIME_MSG,
            )


async def check_booking_access(booking: Booking, user: User) -> None:
    """Проверяет права доступа пользователя к конкретному бронированию.

    Args:
        booking: Объект бронирования.
        user: Текущий пользователь.

    Raises:
        HTTPException: Если доступ запрещен.

    """
    is_admin = user.role == UserRole.ADMIN
    is_owner = booking.user_id == user.id

    if is_admin:
        return

    if user.role == UserRole.USER and not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )

    if user.role == UserRole.MANAGER:
        # Убеждаемся, что у пользователя загружены управляемые кафе
        # current_user зависимость должна это обеспечивать
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_ACCESS_DENIED_MSG,
            )


async def validate_booking_modification_policy(booking: Booking) -> None:
    """Проверяет, можно ли изменять или отменять бронирование
    согласно бизнес-правилам.

    Args:
        booking: Объект бронирования.

    Raises:
        HTTPException: Если изменение/отмена запрещены.

    """
    if (
        booking.booking_date < date.today()
        or booking.status in [
            BookingStatus.CANCELED,
            BookingStatus.ACTIVE,
        ]
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.CANNOT_MODIFY_PAST_BOOKING_MSG,
        )


async def validate_guest_capacity(
    guest_number: int,
    table_ids: List[int],
    session: AsyncSession,
) -> None:
    """Проверяет, что все столы существуют и что количество гостей
    не превышает их вместимость.
    """
    if not table_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.BOOKING_NO_TABLES_SELECTED_MSG,
        )
    unique_table_ids = list(set(table_ids))
    tables = await table_crud.get_multi_by_ids(unique_table_ids, session)

    if len(tables) != len(unique_table_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.BOOKING_TABLES_NOT_FOUND_MSG,
        )

    total_seats = sum(table.seats for table in tables)
    if guest_number > total_seats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.BOOKING_GUESTS_EXCEED_CAPACITY_MSG.format(
                guest_number=guest_number, total_seats=total_seats,
            ),
        )


async def validate_tables_belong_to_cafe(
    table_ids: List[int],
    cafe_id: int,
    session: AsyncSession,
) -> None:
    """Проверяет, что все столы из списка принадлежат указанному кафе."""
    unique_table_ids = list(set(table_ids))
    tables = await table_crud.get_multi_by_ids(unique_table_ids, session)

    if len(tables) != len(unique_table_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.BOOKING_TABLES_NOT_FOUND_MSG,
        )

    for table in tables:
        if table.cafe_id != cafe_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=Messages.TABLES_MUST_BELONG_TO_CAFE_MSG,
            )


async def managers_all_exist(
    managers_list: list[int],
    session: AsyncSession
) -> None:
    
    managers = await user_crud.get_multi(session)
    print(len(managers))
    print(len(managers_list))
    # if len(managers) != len(managers_list):
    #     raise HTTPException(
    #         status_code=Constants.HTTP_404_NOT_FOUND,
    #         detail="Один или несколько менеджеров не найдены",
    # )
# # Проверить, что все пользователи имеют роль MANAGER
#     if not all(m.role == UserRole.MANAGER for m in managers):
#         raise HTTPException(
#             status_code=Constants.HTTP_400_BAD_REQUEST,
#             detail="Указаны пользователи с неправильной ролью",
#         )

    