from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator
from app.core.constants import Messages


class TableBaseConfig:
    """Общая конфигурация для всех табличных схем"""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'seats': 4,
                'description': 'Стол у окна на 4 места',
            },
        },
    )


class TableBase(BaseModel):
    """Базовая схема для стола."""

    seats: Optional[int] = None
    description: Optional[str] = None

    @field_validator("seats")
    @classmethod
    def seats_positive(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v <= 0:
            raise ValueError(Messages.SEATS_POSITIVE_ERROR_MSG)
        return v


class TableCreate(TableBase):
    """Схема для создания стола."""

    seats: int


class TableUpdate(TableBase):
    """Схема для обновления стола."""

    is_active: Optional[bool] = None


class TableInfo(TableBase):
    id: int
    cafe_id: int
    seats: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TableShortInfo(TableBase):
    id: int
    cafe_id: int
    seats: int


TableCreate.model_config = TableBaseConfig.model_config
TableUpdate.model_config = TableBaseConfig.model_config
TableInfo.model_config = TableBaseConfig.model_config
