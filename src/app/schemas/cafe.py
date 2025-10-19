from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserShortInfo


class CafeBase(BaseModel):
    """Базовая схема кафе."""

    name: str = Field(..., example='Bulochka')
    address: str = Field(..., example='Red Square, 1')
    phone: str = Field(..., example='+79997777777')
    description: str = Field(..., example='family lounge')
    photo_id: UUID


class CafeInfo(CafeBase):
    """Схема для отображения информации о кафе."""

    id: int
    managers: List[UserShortInfo]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'id': 1,
                'name': 'Bulochka',
                'address': 'Red Square, 1',
                'phone': '+79997777777',
                'description': 'family lounge',
                'photo_id': '3fa85f64-5717-4562-b3fc-2c963f66afa6',
                'is_active': True,
                'managers': [
                    {'username': 'manager1',
                     'email': 'manager1@user.com',
                     'phone': '+70000000000',
                     'tg_id': '1',
                     'id': 1,
                     },
                ],
                'created_at': '2024-10-01T12:00:00',
                'updated_at': '2024-10-01T12:00:00',
            },
        },
    )


class CafeCreate(CafeBase):
    """Схема для создания кафе."""

    managers_id: List[int]


class CafeShortInfo(CafeBase):
    """Схема для отображения сокращенной информации о кафе."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class CafeUpdate(BaseModel):
    """Схема обновления кафе."""

    id: Optional[int] = None
    name: Optional[str] = None  # Field(None, example='Bulochka')
    address: Optional[str] = None  # Field(None, example='Red Square, 1')
    phone: Optional[str] = None  # Field(None, example='+79997777777')
    description: Optional[str] = None  # Field(None, example='family lounge')
    photo_id: Optional[UUID] = None
    managers_id: Optional[List[UserShortInfo]] = None
    is_active: Optional[bool] = None
