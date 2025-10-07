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


class PhoneTgIdValidatorMixin(BaseModel):
    """Миксин с валидаторами для phone и tg_id."""

    @field_validator('phone', check_fields=False)
    @classmethod
    def validate_phone_field(cls, value: Optional[str]) -> Optional[str]:
        """Валидация поля phone."""
        if value is not None:
            result = validate_phone(value)
            if result is None:
                raise ValueError('Неверный формат телефона')
            return result
        return value

    @field_validator('tg_id', check_fields=False)
    @classmethod
    def validate_tg_id_field(cls, value: Optional[str]) -> Optional[str]:
        """Валидация поля tg_id."""
        if value is not None:
            result = validate_tg_id(value)
            if result is None:
                raise ValueError('Неверный формат Telegram ID')
            return result
        return value


class PasswordValidatorMixin(BaseModel):
    """Миксин с валидатором пароля."""

    @field_validator('password', check_fields=False)
    @classmethod
    def validate_password_field(cls, value: Optional[str]) -> Optional[str]:
        """Валидация поля password."""
        if value is not None:
            return validate_password(value)
        return value


class EmailNotInPasswordMixin(BaseModel):
    """Миксин для проверки email в пароле."""

    @model_validator(mode='after')
    def check_email_not_in_password(self):
        """Проверка, что email не содержится в пароле."""
        if (
            hasattr(self, 'email')
            and hasattr(self, 'password')
            and self.email
            and self.password
            and self.email in self.password
        ):
            raise ValueError('Пароль не должен содержать email')
        return self


class UserBase(PhoneTgIdValidatorMixin):
    """Базовая схема пользователя с общими полями."""

    username: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    tg_id: Optional[str] = None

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


class UserCreate(
    schemas.BaseUserCreate,
    UserBase,
    PasswordValidatorMixin,
    EmailNotInPasswordMixin,
):
    """Схема для создания пользователя (POST)."""

    # ВАЖНО: Переопределяем email как Optional, т.к. BaseUserCreate
    # требует обязательный email, а нам нужна регистрация через phone
    email: Optional[EmailStr] = None
    role: int = 0  # По умолчанию обычный пользователь

    @field_validator('role')
    @classmethod
    def validate_role_field(cls, value: int) -> int:
        """Валидация роли пользователя."""
        if value not in [0, 1, 2]:  # USER, MANAGER, ADMIN
            raise ValueError(
                'Роль должна быть 0 (пользователь), '
                '1 (менеджер) или 2 (администратор)',
            )
        return value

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


class UserShortInfo(UserBase):
    """Краткая информация о пользователе (для списков, связей и т.д.)."""

    id: int

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            'example': {
                'id': 1,
                'username': 'ivan_petrov',
                'email': 'ivan.petrov@example.com',
                'phone': '+79123456789',
                'tg_id': '123456789',
            },
        },
    )


class UserUpdate(
    schemas.BaseUserUpdate,
    PhoneTgIdValidatorMixin,
    PasswordValidatorMixin,
    EmailNotInPasswordMixin,
):
    """Схема для обновления пользователя (PATCH)."""

    username: Optional[str] = None
    phone: Optional[str] = None
    tg_id: Optional[str] = None
    role: Optional[int] = None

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
