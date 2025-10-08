from datetime import datetime, time
from typing import Optional, TYPE_CHECKING

from pydantic import (
    BaseModel,
    ConfigDict
)

if TYPE_CHECKING:
    from app.schemas import CafeShortInfo


class TimeSlotBase(BaseModel):
    """Базовый класс для схем временных слотов."""

    start_time: time
    end_time: time
    description: str


class TimeSlotCreate(TimeSlotBase):
    """Схема для создания слота времени."""

    cafe_id: int


class TimeSlotInfo(TimeSlotBase):
    """Схема для отображения информации о слоте времени."""
    id: int
    cafe: 'CafeShortInfo'
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TimeSlotShortInfo(TimeSlotBase):
    """Схема для отображения частичной информации о слоте времени."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class TimeSlotUpdate(BaseModel):
    """Схема для обновления данных о слоте времени."""

    cafe_id: Optional[int] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
