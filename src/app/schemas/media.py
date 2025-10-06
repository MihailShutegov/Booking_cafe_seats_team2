import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MediaBase(BaseModel):
    """Базовая схема для медиафайлов."""

    original_filename: str
    content_type: str
    file_size: int


class MediaCreate(MediaBase):
    """Схема для создания медиафайла."""

    file_path: str


class MediaRead(MediaBase):
    """Схема для чтения медиафайла."""

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MediaResponse(BaseModel):
    """Схема ответа с ID медиафайла."""

    media_id: uuid.UUID
