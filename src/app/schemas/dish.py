from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.cafe import CafeShortInfo


class DishBase(BaseModel):
    """Базовая схема блюда."""

    name: str
    description: str
    photo_id: UUID
    price: float = Field(gt=0, description='Цена должна быть больше 0')


class DishCreate(DishBase):
    """Схема для создания блюда."""

    cafes_id: List[int]


class DishInfo(DishBase):
    """Схема для отображения информации о блюде."""

    id: int
    cafes: List[CafeShortInfo]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DishUpdate(BaseModel):
    """Схема для обновления блюда."""

    name: Optional[str] = None
    description: Optional[str] = None
    photo_id: Optional[UUID] = None
    price: Optional[float] = Field(
        None, gt=0, description='Цена должна быть больше 0',
    )
    cafes_id: Optional[List[int]] = None
    is_active: Optional[bool] = None
