from datetime import datetime
from typing import Optional

from fastapi_users import schemas
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    field_validator,
    model_validator,
)

from app.schemas.validators import (
    validate_password,
    validate_phone,
    validate_tg_id,
)


class LoginRequest(BaseModel):
    """Схема для логина по email или phone."""

    login: str  # email или phone
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'login': 'ivan.petrov@example.com',  # или '+79123456789'
                'password': 'SecurePass123',
            },
        },
    )


# Алиас для совместимости с FastAPI Users
class LoginForm(BaseModel):
    """Форма для логина (совместимость с FastAPI Users)."""

    login: str  # email или phone
    password: str


class UserBase(BaseModel):
    """Базовая схема пользователя с общими полями."""

    username: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    tg_id: Optional[str] = None

    @field_validator('phone')
    @classmethod
    def validate_phone_field(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            result = validate_phone(value)
            if result is None:
                raise ValueError('Неверный формат телефона')
            return result
        return value

    @field_validator('tg_id')
    @classmethod
    def validate_tg_id_field(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            result = validate_tg_id(value)
            if result is None:
                raise ValueError('Неверный формат Telegram ID')
            return result
        return value

    @model_validator(mode='after')
    def check_email_or_phone(self):
        """Проверка, что указан email или phone."""
        if not self.email and not self.phone:
            raise ValueError('Необходимо указать email или phone')
        return self

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'username': 'ivan_petrov',
                'email': 'ivan.petrov@example.com',
                'phone': '+79123456789',
                'tg_id': '123456789',
            },
        },
    )


class UserCreate(UserBase, schemas.CreateUpdateDictModel):
    """Схема для создания пользователя (POST)."""

    # Переопределяем email как опциональный
    # (у нас есть валидация в UserBase)
    email: Optional[EmailStr] = None
    role: int = 0  # По умолчанию обычный пользователь

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, value: str) -> str:
        return validate_password(value)

    @field_validator('role')
    @classmethod
    def validate_role_field(cls, value: int) -> int:
        if value not in [0, 1, 2]:  # USER, MANAGER, ADMIN
            raise ValueError(
                'Роль должна быть 0 (пользователь), '
                '1 (менеджер) или 2 (администратор)',
            )
        return value

    @model_validator(mode='after')
    def check_email_not_in_password(self):
        """Проверка, что email не содержится в пароле."""
        if self.email and self.email in self.password:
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
                'role': 0,
            },
        },
    )


class UserRead(schemas.BaseUser[int], UserBase):
    """Схема для чтения данных пользователя (GET)."""

    # Переопределяем email, чтобы он мог быть пустым
    email: Optional[str] = None
    role: int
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
            },
        },
    )


class UserUpdate(schemas.BaseUserUpdate):
    """Схема для обновления пользователя (PATCH)."""

    username: Optional[str] = None
    phone: Optional[str] = None
    tg_id: Optional[str] = None
    role: Optional[int] = None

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
            },
        },
    )
