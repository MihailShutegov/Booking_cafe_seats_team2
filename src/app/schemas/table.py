from datetime import datetime
from typing import List, Optional, TYPE_CHECKING

from pydantic import (
    BaseModel,
    ConfigDict
)

if TYPE_CHECKING:
    from app.schemas import CafeShortInfo


class TableBase(BaseModel):
    """Базовая схема для столов."""

    description: str
    seat_number: int


class TableCreate(TableBase):
    """Схема для создания столов."""

    cafe_id: int


class TableInfo(TableBase):
    """Схема для отображения информации о столе."""

    id: int
    cafe: List['CafeShortInfo']
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TableShortInfo(TableBase):
    """Схема для отображения упрощенной информации о столе."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class TableUpdate(BaseModel):
    """Схема для обновления данных о столе."""

    cafe_id: Optional[int] = None
    description: Optional[str] = None
    seat_number: Optional[int] = None
    is_active: Optional[bool] = None
