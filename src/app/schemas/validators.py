import re
from typing import Optional

from app.core.config import settings


def validate_phone(phone: Optional[str]) -> Optional[str]:
    """
    Валидация телефона:
    - Формат: +7XXXXXXXXXX (11 цифр)
    """
    if phone is None or phone.strip() == '':
        return None
    phone = phone.strip()
    if not re.fullmatch(settings.phone_pattern, phone):
        raise ValueError(
            'Телефон должен быть в формате +7XXXXXXXXXX (11 цифр)'
        )
    return phone


def validate_tg_id(tg_id: Optional[str]) -> Optional[str]:
    """
    Валидация Telegram ID:
    - Должен содержать только цифры
    - Должен быть положительным числом
    """
    if tg_id is None or tg_id.strip() == '':
        return None
    tg_id = tg_id.strip()
    if not tg_id.isdigit():
        raise ValueError('Telegram ID должен содержать только цифры')
    if int(tg_id) <= 0:
        raise ValueError('Telegram ID должен быть положительным числом')
    return tg_id


def validate_password(value: str) -> str:
    """
    Валидация пароля:
    - Минимум 8 символов
    - Минимум одна заглавная буква
    - Минимум одна строчная буква
    - Минимум одна цифра
    """
    if len(value) < 8:
        raise ValueError('Пароль должен содержать минимум 8 символов')

    if not re.search(r'[A-Z]', value):
        raise ValueError(
            'Пароль должен содержать минимум одну заглавную букву'
        )

    if not re.search(r'[a-z]', value):
        raise ValueError(
            'Пароль должен содержать минимум одну строчную букву'
        )

    if not re.search(r'\d', value):
        raise ValueError('Пароль должен содержать минимум одну цифру')

    return value
