import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MediaBase(BaseModel):
    """Базовая схема для медиафайлов."""

    image_path: str


class MediaCreate(MediaBase):
    """Схема для создания медиафайла."""

    pass


class MediaRead(MediaBase):
    """Схема для чтения медиафайла."""

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MediaResponse(BaseModel):
    """Схема ответа с ID медиафайла."""

    media_id: uuid.UUID
