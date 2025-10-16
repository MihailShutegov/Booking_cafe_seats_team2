from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    validate_cafe_exists,
    validate_cafe_id_for_timeslot,
    validate_no_time_overlap,
    validate_time_for_timeslot_update,
    validate_timeslot,
)
from app.core.constants import Descriptions
from app.core.db import get_async_session
from app.core.user import admin_or_manager, current_user
from app.crud.timeslot import timeslot_crud
from app.models import User
from app.schemas import TimeSlotCreate, TimeSlotInfo, TimeSlotUpdate


router = APIRouter()


@router.post(
    "/{cafe_id}/time_slots",
    response_model=TimeSlotInfo,
    dependencies=[Depends(admin_or_manager)],
    summary=Descriptions.CREATE_SLOT_SUMMARY,
    description=Descriptions.CREATE_SLOT_DESCRIPTION,
)
async def create_timeslot_for_cafe(
    timeslot: TimeSlotCreate,
    cafe_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    """
    Создает новый временный слот в кафе.
    Только для администраторов и менеджеров.
    """
    await validate_cafe_id_for_timeslot(cafe_id, timeslot.cafe_id)
    await validate_cafe_exists(session=session, cafe_id=cafe_id)
    await validate_no_time_overlap(
        session=session,
        cafe_id=cafe_id,
        start_time=timeslot.start_time,
        end_time=timeslot.end_time
    )
    new_db_obj = await timeslot_crud.create_timeslot(
        obj_in=timeslot, session=session
    )
    return new_db_obj


@router.get(
    "/{cafe_id}/time_slots",
    response_model=List[TimeSlotInfo],
    summary=Descriptions.GET_SLOTS_SUMMARY,
    description=Descriptions.GET_SLOTS_DESCRIPTION,
)
async def get_all_timeslots_of_the_cafe(
    cafe_id: int,
    show_all: bool = False,
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_async_session),
):
    """
    Получение списка доступных для бронирования временных слотов в кафе.
    Для администраторов и менеджеров - все столы (с возможностью выбора),
    для пользователей - только активные.
    """
    await validate_cafe_exists(session=session, cafe_id=cafe_id)
    return await timeslot_crud.get_all_slots(
        session=session, user=user, cafe_id=cafe_id, show_all=show_all
    )


@router.get(
    "/{cafe_id}/time_slots/{slot_id}",
    response_model=TimeSlotInfo,
    summary=Descriptions.GET_SLOT_SUMMARY,
    description=Descriptions.GET_SLOT_DESCRIPTION,
)
async def get_timeslot_of_the_cafe_by_id(
    cafe_id: int,
    slot_id: int,
    show_all: bool = False,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    """
    Получение информации о временном слоте в кафе по его ID.
    Для администраторов и менеджеров - все столы
    Для пользователей - только активные.
    """
    await validate_cafe_exists(session=session, cafe_id=cafe_id)
    return await validate_timeslot(
        cafe_id=cafe_id,
        slot_id=slot_id,
        show_all=show_all,
        session=session, user=user
    )


@router.patch(
    "/{cafe_id}/time_slots/{slot_id}",
    response_model=TimeSlotInfo,
    dependencies=[Depends(admin_or_manager)],
    summary=Descriptions.UPDATE_SLOT_SUMMARY,
    description=Descriptions.UPDATE_SLOT_DESCRIPTION,
)
async def partially_update_timeslot(
    cafe_id: int,
    slot_id: int,
    timeslot: TimeSlotUpdate,
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_async_session),
):
    """
    Обновление информации о временом слоте в кафе по его ID.
    Только для администраторов и менеджеров.
    """
    await validate_cafe_exists(session=session, cafe_id=cafe_id)
    timeslot_from_db = await validate_timeslot(
        cafe_id=cafe_id,
        slot_id=slot_id,
        show_all=True,
        session=session,
        user=user
    )
    await validate_time_for_timeslot_update(
        start_time=timeslot_from_db.start_time,
        end_time=timeslot_from_db.end_time,
        new_start_time=timeslot.start_time,
        new_end_time=timeslot.end_time,
    )
    await validate_no_time_overlap(
        session=session,
        cafe_id=cafe_id,
        start_time=(
            timeslot.start_time
            if timeslot.start_time is not None
            else timeslot_from_db.start_time
        ),
        end_time=(
            timeslot.end_time
            if timeslot.end_time is not None
            else timeslot_from_db.end_time
        ),
        exclude_slot_id=slot_id
    )
    return await timeslot_crud.update_timeslot(
        db_obj=timeslot_from_db, obj_in=timeslot, session=session
    )
