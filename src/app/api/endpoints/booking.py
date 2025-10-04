# app/api/endpoints/booking.py

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_user
from app.crud.booking import booking_crud
from app.models.booking import BookingStatus
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate, BookingInfo, BookingUpdate

router = APIRouter()


@router.get(
    '/',
    response_model=list[BookingInfo],
    summary='Получение списка бронирований',
)
async def get_all_booking(
    show_all: bool = Query(
        False,
        description='Показывать все бронирования'
    ),
    cafe_id: int | None = Query(None, description='ID кафе для фильтрации'),
    user_id: int | None = Query(
        None,
        description='ID пользователя для фильтрации',
    ),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> list[BookingInfo]:
    """Получение списка бронирований.

    - **Пользователи** видят только свои бронирования.
    - **Менеджеры** видят бронирования только в своих кафе.
    - **Администраторы** видят все бронирования.
    """
    filters = {}
    if user.role == UserRole.USER:
        filters['user_id'] = user.id
    elif user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if not managed_cafe_ids:
            return []  # Менеджер не управляет ни одним кафе
        if cafe_id and cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=403,
                detail='Доступ к бронированиям этого кафе запрещен',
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
        active_only=not show_all,
        **filters,
    )


@router.post(
    '/',
    response_model=BookingInfo,
    status_code=200,
    summary='Создание нового бронирования',
)
async def create_booking(
    booking_in: BookingCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Создает новое бронирование для текущего пользователя."""
    booking, error_msg = await booking_crud.create_booking(
        obj_in=booking_in,
        user=user,
        session=session,
    )
    if error_msg:
        raise HTTPException(status_code=400, detail=error_msg)

    # После создания нужно снова загрузить детали
    return await booking_crud.get_booking_with_details(
        booking.id,
        session,
    )


@router.get(
    '/{booking_id}',
    response_model=BookingInfo,
    summary='Получение информации о бронировании по его ID',
)
async def get_booking_by_id(
    booking_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> BookingInfo:
    """Получение бронирования по ID с проверкой прав доступа."""
    booking = await booking_crud.get_booking_with_details(booking_id, session)
    if not booking:
        raise HTTPException(status_code=404, detail='Бронирование не найдено')

    # Проверка прав доступа
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(status_code=403, detail='Доступ запрещен')
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(status_code=403, detail='Доступ запрещен')

    return booking


@router.patch(
    '/{booking_id}',
    response_model=BookingInfo,
    summary='Обновление информации о бронировании по его ID',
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
        raise HTTPException(status_code=404, detail='Бронирование не найдено')

    # Проверка прав доступа
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(status_code=403, detail='Доступ запрещен')
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(status_code=403, detail='Доступ запрещен')

    # Проверка бизнес-логики: нельзя изменять прошедшее или
    # завершенное/отмененное бронирование
    if (
        booking.booking_date < date.today() or
            booking.status in (
                [BookingStatus.COMPLETED, BookingStatus.CANCELLED]
            )
    ):
        raise HTTPException(
            status_code=400,
            detail=('Нельзя изменить прошедшее, завершенное'
                    ' или отмененное бронирование'),
        )

    # Проверка на пересечение при изменении даты или слотов
    if booking_in.booking_date or booking_in.slot_ids:
        new_date = booking_in.booking_date or booking.booking_date
        new_slots = booking_in.slot_ids or [slot.id for slot in booking.slots]
        overlap = await booking_crud.check_user_booking_overlap(
            user_id=booking.user_id,
            booking_date=new_date,
            slot_ids=new_slots,
            session=session,
            exclude_booking_id=booking_id,
        )
        if overlap:
            raise HTTPException(
                status_code=400,
                detail=('Изменение приведет к пересечению '
                        'с другим вашим бронированием'))

    updated_booking = await booking_crud.update(
        db_obj=booking,
        obj_in=booking_in,
        session=session,
    )

    # После обновления нужно снова загрузить детали
    return await booking_crud.get_booking_with_details(
        updated_booking.id,
        session,
    )
