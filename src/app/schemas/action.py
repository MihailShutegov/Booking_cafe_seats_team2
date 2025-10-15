import uuid
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ActionBase(BaseModel):
    """Базовая схема для акции."""

    description: str
    cafes_id: List[int]
    photo_id: Optional[uuid.UUID] = None


class ActionCreate(ActionBase):
    """Схема для создания акции."""

    pass


class ActionUpdate(BaseModel):
    """Схема для обновления акции."""

    description: Optional[str] = None
    cafes_id: Optional[List[int]] = None
    photo_id: Optional[uuid.UUID] = None
    is_active: Optional[bool] = None


class ActionRead(BaseModel):
    """Схема для чтения акции."""

    id: int
    description: str
    cafes_id: List[int] = Field(default=[], validation_alias='cafes')
    photo_id: Optional[uuid.UUID] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    @field_validator('cafes_id', mode='before')
    @classmethod
    def extract_cafe_ids(cls, v: Any) -> List[int]:
        """Преобразует relationship cafes в список ID."""
        # Если это уже список чисел, возвращаем как есть
        if isinstance(v, list) and all(isinstance(i, int) for i in v):
            return v
        # Если это список объектов Cafe, извлекаем ID
        if isinstance(v, list):
            return [cafe.id for cafe in v if hasattr(cafe, 'id')]
        return []
