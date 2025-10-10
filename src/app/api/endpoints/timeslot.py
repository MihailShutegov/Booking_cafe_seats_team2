from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import (
    UserManager,
    admin_or_manager,
    auth_backend,
    current_administrator,
    current_user,
    fastapi_users,
    get_jwt_strategy,
    get_user_manager,
    optional_current_user,
)
from app.crud.timeslot import timeslot_crud
from app.models import TimeSlot, User
from app.schemas import (
    TimeSlotCreate,
    TimeSlotInfo,
    TimeSlotShortInfo,
    TimeSlotUpdate
)


router = APIRouter()


@router.post(
    '/{cafe_id}/time_slots',
    response_model=TimeSlotInfo,
    summary=Descriptions.CREATE_SLOT_SUMMARY,
    description=Descriptions.CREATE_SLOT_DESCRIPTION
)
async def create_timeslot_for_cafe(
    timeslot: TimeSlotCreate,
    cafe_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Создает новый временный слот в кафе.
    Только для администраторов и менеджеров.
    """
    ...


@router.get(
    '/{cafe_id}/time_slots',
    response_model=List[TimeSlotInfo],
    summary=Descriptions.GET_SLOTS_SUMMARY,
    description=Descriptions.GET_SLOTS_DESCRIPTION
)
async def get_all_timeslots_of_the_cafe(
    cafe_id: int,
    show_all: bool = False,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Получение списка доступных для бронирования временных слотов в кафе.
    Для администраторов и менеджеров - все столы (с возможностью выбора),
    для пользователей - только активные.
    """
    ...


@router.get(
    '/{cafe_id}/time_slots/{slot_id}',
    response_model=TimeSlotInfo,
    summary=Descriptions.GET_SLOT_SUMMARY,
    description=Descriptions.GET_SLOT_DESCRIPTION
)
async def get_timeslot_of_the_cafe_by_id(
    cafe_id: int,
    slot_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Получение информации о временном слоте в кафе по его ID.
    Для администраторов и менеджеров - все столы
    Для пользователей - только активные.
    """
    ...


@router.patch(
    '/{cafe_id}/time_slots/{slot_id}',
    response_model=TimeSlotInfo,
    summary=Descriptions.UPDATE_SLOT_SUMMARY,
    description=Descriptions.UPDATE_SLOT_DESCRIPTION
)
async def partially_update_timeslot(
    cafe_id: int,
    slot_id: int,
    timeslot: TimeSlotUpdate,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Обновление информации о временом слоте в кафе по его ID.
    Только для администраторов и менеджеров.
    """
    ...
