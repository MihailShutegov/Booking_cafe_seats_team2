from typing import Optional

from pydantic import EmailStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_title: str = 'Cafe Reservation System'
    description: str = 'Aplication for cafe reservation'
    secret: str = 'SECRET'
    first_superuser_email: Optional[EmailStr] = None
    first_superuser_password: Optional[str] = None
    first_superuser_username: str = 'admin'
    first_superuser_phone: str = '+70000000000'
    first_superuser_tg_id: str = '1'
    jwt_token_lifetime: int = 3600
    user_password_min_len: int = 8
    user_password_max_len: int = 24
    # Регулярное выражение для проверки
    # правила пароля (например: минимум 1 буква, 1 цифра и 1 спецсимвол)
    password_pattern: str = (
        r'^(?=.*[A-Za-z])(?=.*\d)'
        r'(?=.*[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?~`])'
        r'[A-Za-z\d!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?~`]{8,}$'
        )
    phone_pattern: str = r'^\+7\d{10}$'

    logging_format: str = '%(asctime)s - %(levelname)s - %(message)s'
    logging_dt_format: str = '%Y-%m-%d %H:%M:%S'

    postgres_port: int
    postgres_password: str
    postgres_user: str
    postgres_db: str
    postgres_host: str

    class Config:
        env_file = '.env'


settings = Settings()


def get_async_db_url() -> str:
    """Возвращает асинхронный URL для подключения к БД"""
    return (
        f'postgresql+asyncpg://{settings.postgres_user}:'
        f'{settings.postgres_password}@'
        f'{settings.postgres_host}:{settings.postgres_port}/'
        f'{settings.postgres_db}'
    )
