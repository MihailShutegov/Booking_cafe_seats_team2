from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator

from app.core.constants import Messages
from app.schemas.cafe import CafeShortInfo


class TableBaseConfig:
    """Общая конфигурация для всех табличных схем."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'seat_number': 4,
                'description': 'Стол у окна на 4 места',
            },
        },
    )


class TableBase(BaseModel):
    """Базовая схема для стола."""

    seat_number: Optional[int] = None
    description: Optional[str] = None

    @field_validator('seat_number')
    @classmethod
    def seat_number_positive(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v <= 0:
            raise ValueError(Messages.SEATS_POSITIVE_ERROR_MSG)
        return v


class TableCreate(TableBase):
    """Схема для создания стола."""

    seat_number: int


class TableUpdate(TableBase):
    """Схема для обновления стола."""

    cafe_id: Optional[int] = None
    seat_number: Optional[int] = None
    is_active: Optional[bool] = None


class TableInfo(TableBase):
    id: int
    cafe: CafeShortInfo
    seat_number: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'id': 1,
                'cafe': {
                    'id': 1,
                    'name': 'Bulochka',
                    'address': 'Red Square, 1',
                    'phone': '+79997777777',
                    'description': 'family lounge',
                    'photo_id': '3fa85f64-5717-4562-b3fc-2c963f66afa6',
                },
                'seat_number': 4,
                'description': 'Стол у окна на 4 места',
                'is_active': True,
                'created_at': '2024-10-01T12:00:00',
                'updated_at': '2024-10-01T12:00:00',
            },
        },
    )


class TableShortInfo(TableBase):
    id: int
    seat_number: int


TableCreate.model_config = TableBaseConfig.model_config
TableUpdate.model_config = TableBaseConfig.model_config
