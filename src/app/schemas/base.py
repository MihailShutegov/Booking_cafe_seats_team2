from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BaseEntity(BaseModel):
    """Базовая схема для всех сущностей с общими полями."""

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
