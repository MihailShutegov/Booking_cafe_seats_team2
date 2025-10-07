from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict
)

# if TYPE_CHECKING:
#     from app.schemas import UserShortInfo


class CafeBase(BaseModel):
    """Базовая схема кафе."""

    name: str
    address: str
    phone: str
    description: str
#    photo_id: UUID


class CafeCreate(CafeBase):
    """Схема для создания кафе."""

#    managers: List[int]
    pass


class CafeInfo(CafeBase):
    """Схема для отображения информации о кафе."""

    id: int
    managers: Optional[List[int]] = None
#    managers: List[int]  # int заменить на UserShortInfo после реализации
    photo_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CafeShortInfo(CafeBase):
    """Схема для отображения сокращенной информации о кафе."""
    id: int

    model_config = ConfigDict(from_attributes=True)


class CafeUpdate(BaseModel):
    """Схема для обновления кафе."""

    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None
    photo_id: Optional[UUID] = None
    managers: Optional[List[int]] = None
    is_active: Optional[bool] = None