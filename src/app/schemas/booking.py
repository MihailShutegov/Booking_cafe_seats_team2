from datetime import date, datetime
from typing import List, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.core.constants import Constants
from app.models.booking import BookingStatus

# --- Заглушки для вложенных схем ---


class UserInfo(BaseModel):
    """Схема для отображения информации о пользователе. Заглушка."""

    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class CafeInfo(BaseModel):
    """Схема для отображения информации о кафе. Заглушка."""

    id: int
    name: str
    address: str

    model_config = ConfigDict(from_attributes=True)


class TableInfo(BaseModel):
    """Схема для отображения информации о столе. Заглушка."""

    id: int
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class SlotInfo(BaseModel):
    """Схема для отображения информации о временном слоте. Заглушка."""

    id: int
    start_time: datetime
    end_time: datetime

    model_config = ConfigDict(from_attributes=True)

# --- конец заглушек ---


class BookingBase(BaseModel):
    """Базовая схема бронирования."""

    cafe_id: int
    guest_number: int = Field(
        gt=0,
        description='Количество гостей должно быть больше 0',
    )
    booking_date: date
    note: Optional[str] = Field(None, max_length=Constants.NOTE_MAX_LENGTH)


class BookingCreate(BookingBase):
    """Схема для создания бронирования."""

    table_ids: List[int] = Field(min_length=1)
    slot_ids: List[int] = Field(min_length=1)

    @field_validator('booking_date')
    @classmethod
    def validate_booking_date(cls, value: date) -> date:
        """Валидация даты бронирования."""
        if value < date.today():
            raise ValueError('Нельзя забронировать на прошедшую дату')
        return value

    @model_validator(mode='after')
    def check_tables_and_slots(self) -> 'BookingCreate':
        """Проверка, что выбраны столы и слоты."""
        if not self.table_ids:
            raise ValueError('Необходимо выбрать хотя бы один столик')
        if not self.slot_ids:
            raise ValueError('Необходимо выбрать хотя бы один временной слот')
        return self


class BookingUpdate(BaseModel):
    """Схема для обновления бронирования."""

    cafe_id: Optional[int] = None
    guest_number: Optional[int] = Field(None, gt=0)
    booking_date: Optional[date] = None
    table_ids: Optional[list[int]] = None
    slot_ids: Optional[list[int]] = None
    status: Optional[BookingStatus] = None

    @field_validator('booking_date')
    @classmethod
    def validate_booking_date(cls, value: date | None) -> date | None:
        """Валидация даты бронирования при обновлении."""
        if value and value < date.today():
            raise ValueError('Нельзя изменить бронирование на прошедшую дату')
        return value


class BookingInfo(BookingBase):
    """Схема для отображения информации о бронировании."""

    id: int
    guest_number: int
    booking_date: date
    note: Optional[str]
    status: BookingStatus
    created_at: datetime
    updated_at: datetime

    user: UserInfo
    cafe: CafeInfo
    tables: List[TableInfo]
    slots: List[SlotInfo]

    model_config = ConfigDict(from_attributes=True)
