import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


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


class ActionRead(ActionBase):
    """Схема для чтения акции."""

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
