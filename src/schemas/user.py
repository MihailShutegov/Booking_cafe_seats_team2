from datetime import datetime
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    field_validator,
    model_validator,
)

from src.schemas.validators import (
    validate_password,
    validate_phone,
    validate_tg_id,
)


class UserBase(BaseModel):
    """Базовая схема пользователя с общими полями."""

    username: str
    email: EmailStr
    phone: str
    tg_id: str

    @field_validator('phone')
    @classmethod
    def validate_phone_field(cls, value: str) -> str:
        result = validate_phone(value)
        if result is None:
            raise ValueError('Телефон является обязательным полем')
        return result

    @field_validator('tg_id')
    @classmethod
    def validate_tg_id_field(cls, value: str) -> str:
        result = validate_tg_id(value)
        if result is None:
            raise ValueError('Telegram ID является обязательным полем')
        return result

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'username': 'ivan_petrov',
                'email': 'ivan.petrov@example.com',
                'phone': '+79123456789',
                'tg_id': '123456789',
            }
        }
    )


class UserCreate(UserBase):
    """Схема для создания пользователя (POST)."""

    password: str

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, value: str) -> str:
        return validate_password(value)

    @model_validator(mode='after')
    def check_email_not_in_password(self):
        """Проверка, что email не содержится в пароле."""
        if self.email in self.password:
            raise ValueError('Пароль не должен содержать email')
        return self

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'username': 'ivan_petrov',
                'email': 'ivan.petrov@example.com',
                'phone': '+79123456789',
                'tg_id': '123456789',
                'password': 'SecurePass123',
            }
        }
    )


class UserRead(UserBase):
    """Схема для чтения данных пользователя (GET)."""

    id: int
    role: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'id': 1,
                'username': 'ivan_petrov',
                'email': 'ivan.petrov@example.com',
                'phone': '+79123456789',
                'tg_id': '123456789',
                'role': 0,
                'is_active': True,
                'created_at': '2024-10-01T12:00:00',
                'updated_at': '2024-10-01T12:00:00',
            }
        }
    )


class UserUpdate(BaseModel):
    """Схема для обновления пользователя (PATCH)."""

    username: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    tg_id: Optional[str] = None
    role: Optional[int] = None
    password: Optional[str] = None

    @field_validator('phone')
    @classmethod
    def validate_phone_field(cls, value: Optional[str]) -> Optional[str]:
        return validate_phone(value)

    @field_validator('tg_id')
    @classmethod
    def validate_tg_id_field(cls, value: Optional[str]) -> Optional[str]:
        return validate_tg_id(value)

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            return validate_password(value)
        return value

    @model_validator(mode='after')
    def check_email_not_in_password(self):
        """Проверка, что email не содержится в пароле."""
        if self.email and self.password and self.email in self.password:
            raise ValueError('Пароль не должен содержать email')
        return self

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'username': 'ivan_petrov_new',
                'email': 'ivan.new@example.com',
                'phone': '+79987654321',
                'tg_id': '987654321',
                'role': 1,
                'password': 'NewSecurePass123',
            }
        }
    )
