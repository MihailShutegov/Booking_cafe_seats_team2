from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import current_user
from app.crud.booking import booking_crud
from app.logging import get_logger
from app.models.booking import BookingStatus
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate, BookingInfo, BookingUpdate
from app.services.notification_service import notification_service


logger = get_logger(__name__)

router = APIRouter()


@router.get(
    '/',
    response_model=List[BookingInfo],
    summary=Descriptions.GET_ALL_BOOKINGS_SUMMARY,
    description=Descriptions.GET_ALL_BOOKINGS_DESCRIPTION,
)
async def get_all_bookings(
    show_all: bool = Query(
        False,
        description=Descriptions.BOOKING_SHOW_ALL_DESCRIPTION,
    ),
    cafe_id: int | None = Query(
        None, description=Descriptions.CAFE_ID_DESCRIPTION,
    ),
    user_id: int | None = Query(
        None,
        description=Descriptions.BOOKING_USER_ID_DESCRIPTION,
    ),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[BookingInfo]:
    """Получение списка бронирований с учетом ролей и прав доступа."""
    filters = {}
    is_admin_or_manager = user.role in [UserRole.ADMIN, UserRole.MANAGER]

    if user.role == UserRole.USER:
        filters['user_id'] = user.id
    elif user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if not managed_cafe_ids:
            return []

        if cafe_id and cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_FORBIDDEN_CAFE_MSG,
            )

        filters['managed_cafe_ids'] = managed_cafe_ids
        if cafe_id:
            filters['cafe_id'] = cafe_id
        if user_id:
            filters['user_id'] = user_id
    elif user.role == UserRole.ADMIN:
        if cafe_id:
            filters['cafe_id'] = cafe_id
        if user_id:
            filters['user_id'] = user_id

    return await booking_crud.get_multi_with_details(
        session=session,
        active_only=not (is_admin_or_manager and show_all),
        **filters,
    )


@router.post(
    '/',
    response_model=BookingInfo,
    status_code=status.HTTP_201_CREATED,
    summary=Descriptions.CREATE_BOOKING_SUMMARY,
)
async def create_booking(
    booking_in: BookingCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Создает новое бронирование для текущего пользователя.
    Проверяет, что у пользователя нет пересекающихся бронирований.
    """
    booking, error_msg = await booking_crud.create_booking(
        obj_in=booking_in,
        user=user,
        session=session,
    )
    if error_msg:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg,
        )

    # После создания нужно снова загрузить детали для полного ответа
    created_booking = await booking_crud.get_booking_with_details(
        booking.id,
        session,
    )
    if not created_booking:
        # Эта ситуация не должна произойти, но для надёжности
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=Messages.CREATE_BOOKING_ERROR_MSG,
        )

    # Отправляем уведомления о создании бронирования
    try:
        await notification_service.send_booking_created_notifications(
            booking=created_booking,
            session=session
        )
    except Exception as e:
        # Логируем ошибку, но не прерываем создание бронирования
        logger.error(
            f'Не удалось отправить уведомления '
            f'о создании бронирования: {str(e)}'
        )

    return created_booking


@router.get(
    '/{booking_id}',
    response_model=BookingInfo,
    summary=Descriptions.GET_BOOKING_BY_ID_SUMMARY,
)
async def get_booking_by_id(
    booking_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Получение бронирования по ID с проверкой прав доступа."""
    booking = await booking_crud.get_booking_with_details(booking_id, session)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.BOOKING_NOT_FOUND_MSG,
        )

    # Проверка прав доступа
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_ACCESS_DENIED_MSG,
            )

    return booking


@router.patch(
    '/{booking_id}',
    response_model=BookingInfo,
    summary=Descriptions.UPDATE_BOOKING_SUMMARY,
)
async def update_booking_by_id(
    booking_id: int,
    booking_in: BookingUpdate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Обновление бронирования по ID с проверкой прав и бизнес-логики."""
    booking = await booking_crud.get(booking_id, session)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.BOOKING_NOT_FOUND_MSG,
        )

    # Проверка прав доступа
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_ACCESS_DENIED_MSG,
            )

    # Проверка бизнес-логики: нельзя изменять прошедшее, отмененное
    # или уже активное бронирование
    if (
        booking.booking_date < date.today()
        or booking.status in [BookingStatus.CANCELED, BookingStatus.ACTIVE]
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.CANNOT_MODIFY_PAST_BOOKING_MSG,
        )

    # Проверка на пересечение при изменении даты или слотов
    if booking_in.booking_date or booking_in.slot_ids:
        new_date = booking_in.booking_date or booking.booking_date
        # Для получения id из связи M2M нужен await
        current_slots = await booking.awaitable_attrs.time_slots
        new_slots = booking_in.slot_ids or [slot.id for slot in current_slots]

        overlap = await booking_crud.check_user_booking_overlap(
            user_id=booking.user_id,
            booking_date=new_date,
            slot_ids=new_slots,
            session=session,
            exclude_booking_id=booking_id,
        )
        if overlap:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=Messages.BOOKING_OVERLAP_MSG,
            )

    # Сохраняем старые значения для определения изменений
    old_booking_date = booking.booking_date
    old_slot_ids = [
        slot.id for slot in await booking.awaitable_attrs.time_slots
    ]

    updated_booking = await booking_crud.update(
        db_obj=booking,
        obj_in=booking_in,
        session=session,
    )

    # После обновления нужно снова загрузить детали для полного ответа
    refreshed_booking = await booking_crud.get_booking_with_details(
        updated_booking.id,
        session,
    )
    if not refreshed_booking:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=Messages.UPDATE_BOOKING_ERROR_MSG,
        )

    # Определяем изменения для уведомлений
    changes = {}
    if old_booking_date != refreshed_booking.booking_date:
        changes['booking_date'] = {
            'old': old_booking_date.isoformat(),
            'new': refreshed_booking.booking_date.isoformat()
        }

    new_slot_ids = [slot.id for slot in refreshed_booking.time_slots]
    if set(old_slot_ids) != set(new_slot_ids):
        changes['time_slots'] = {
            'old': old_slot_ids,
            'new': new_slot_ids
        }

    # Отправляем уведомления об обновлении бронирования
    if changes:
        try:
            await notification_service.send_booking_updated_notifications(
                booking=refreshed_booking,
                session=session,
                changes=changes
            )
        except Exception as e:
            logger.error(
                f'Не удалось отправить уведомления '
                f'об обновлении бронирования: {str(e)}'
            )

    return refreshed_booking


@router.patch(
    '/{booking_id}/cancel',
    response_model=BookingInfo,
    summary='Отмена бронирования',
    description='Отмена бронирования с отправкой уведомлений'
)
async def cancel_booking(
    booking_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Отмена бронирования с проверкой прав и отправкой уведомлений."""
    booking = await booking_crud.get(booking_id, session)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.BOOKING_NOT_FOUND_MSG,
        )

    # Проверка прав доступа
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_ACCESS_DENIED_MSG,
            )

    # Проверка возможности отмены
    if booking.status == BookingStatus.CANCELED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Бронирование уже отменено',
        )
    if booking.status == BookingStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Нельзя отменить активное бронирование',
        )

    # Обновляем статус бронирования
    booking.status = BookingStatus.CANCELED
    await session.commit()
    await session.refresh(booking)

    # Загружаем полные детали для ответа
    cancelled_booking = await booking_crud.get_booking_with_details(
        booking.id,
        session,
    )
    if not cancelled_booking:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Ошибка при загрузке отмененного бронирования',
        )

    # Отправляем уведомления об отмене
    try:
        await notification_service.send_booking_cancelled_notifications(
            booking=cancelled_booking,
            session=session,
            cancelled_by=user
        )
    except Exception as e:
        logger.error(
            f'Не удалось отправить уведомления '
            f'об отмене бронирования: {str(e)}'
        )

    return cancelled_booking
