from datetime import datetime, time
from typing import TYPE_CHECKING, Optional

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)

from app.core.constants import Constants, Messages

if TYPE_CHECKING:
    from app.schemas import CafeShortInfo


class TimeSlotBase(BaseModel):
    """Базовый класс для схем временных слотов."""

    start_time: time
    end_time: time
    description: str = Field(
        ...,
        min_length=1,
        max_length=Constants.DESCRIPTION_LEN,
        description=(Messages.INVALID_DESCRIPTION_LEN_MSG)
    )

    @model_validator(mode='after')
    def validate_time(cls, values):
        if values.start_time >= values.end_time:
            raise ValueError(Messages.INVALID_TIME_MSG)
        return values


class TimeSlotCreate(TimeSlotBase):
    """Схема для создания слота времени."""

    cafe_id: int = Field(..., ge=0, description=Messages.INVALID_CAFE_ID_MSG)

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'cafe_id': '1',
                'start_time': '13:00',
                'end_time': '14:00',
                'description': 'timeslot description'
            },
        },
    )


class TimeSlotInfo(TimeSlotBase):
    """Схема для отображения информации о слоте времени."""

    id: int
    cafe: 'CafeShortInfo'
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'id': '1',
                'cafe': {
                    'id': 1,
                    'name': 'Cafe name',
                    'address': 'Cafe address',
                    'phone': '+79123456789',
                    'description': 'Cafe descripton',
                    'photo_id': '3fa85f64-5717-4562-b3fc-2c963f66afa6'
                    },
                'start_time': '13:00',
                'end_time': '14:00',
                'description': 'timeslot description',
                'is_active': True,
                'created_at': '2025-10-08T09:35:20.562Z',
                'updated_at': '2025-10-08T09:35:20.562Z'
            },
        },
    )


class TimeSlotShortInfo(TimeSlotBase):
    """Схема для отображения частичной информации о слоте времени."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class TimeSlotUpdate(BaseModel):
    """Схема для обновления данных о слоте времени."""

    cafe_id: int = Field(None, ge=0, description=Messages.INVALID_CAFE_ID_MSG)
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    description: Optional[str] = Field(
        None,
        min_length=1,
        max_length=Constants.DESCRIPTION_LEN,
        description=(Messages.INVALID_DESCRIPTION_LEN_MSG)
    )
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_time(cls, values):
        if (values.start_time and values.end_time
                and values.start_time >= values.end_time):
            raise ValueError(Messages.INVALID_TIME_MSG)
        return values

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'cafe_id': '2',
                'start_time': '13:00',
                'end_time': '14:00',
                'description': 'timeslot new description',
                'is_active': True
            },
        },
    )
