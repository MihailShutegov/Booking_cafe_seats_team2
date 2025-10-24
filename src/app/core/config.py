from typing import Optional

from pydantic import EmailStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_title: str = 'Cafe Reservation System'
    description: str = 'Aplication for cafe reservation'
    secret: str = 'SECRET'
    first_superuser_email: Optional[EmailStr] = 'admin@example.com'
    first_superuser_password: Optional[str] = 'admin123'
    first_superuser_username: str = 'admin'
    first_superuser_phone: str = '+70000000000'
    first_superuser_tg_id: str = '1'
    jwt_token_lifetime: int = 3600
    user_password_min_len: int = 8
    user_password_max_len: int = 24

    phone_pattern: str = r'^\+7\d{10}$'

    # Настройки логирования
    log_level: str = 'INFO'
    log_format: str = (
        '{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | '
        '{name}:{function}:{line} | {message}'
    )
    log_file: str = 'logs/app.log'
    log_error_file: str = 'logs/errors.log'
    log_rotation: str = '10 MB'
    log_retention: str = '30 days'
    log_compression: str = 'zip'
    log_colorize: bool = True
    log_backtrace: bool = True
    log_diagnose: bool = True

    postgres_port: int
    postgres_password: str
    postgres_user: str
    postgres_db: str
    postgres_host: str

    # Настройки Celery и RabbitMQ
    rabbitmq_user: str = 'admin'
    rabbitmq_password: str = 'admin123'
    rabbitmq_host: str = 'localhost'
    rabbitmq_port: int = 5672
    celery_broker_url: str = 'amqp://admin:admin123@localhost:5672//'
    celery_result_backend: str = 'rpc://'

    # Redis настройки
    redis_host: str = 'localhost'
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_cache_ttl: int = 1800  # 30 минут в секундах
    redis_max_connections: int = 10  # Настройка максимальных подключений

    # PgAdmin настройки
    pgadmin_default_email: str = 'admin@admin.com'
    pgadmin_default_password: str = 'admin'
    pgadmin_port: int = 5050

    # RabbitMQ Management
    rabbitmq_management_port: int = 15672

    # Flower настройки
    flower_port: int = 5555
    flower_user: str = 'admin'
    flower_password: str = 'admin'

    # Nginx настройки
    nginx_port: int = 80

    # Docker настройки
    docker_image: str = 'alexeyfilichkin/cafe-reservation:latest'
    docker_token: Optional[str] = None

    @property
    def redis_url(self) -> str:
        if self.redis_password:
            return (
                f'redis://:{self.redis_password}@{self.redis_host}:'
                f'{self.redis_port}/{self.redis_db}'
            )
        return f'redis://{self.redis_host}:{self.redis_port}/{self.redis_db}'

    class Config:
        env_file = '../infra/.env'


settings = Settings()


def get_async_db_url() -> str:
    """Возвращает асинхронный URL для подключения к БД."""
    return (
        f'postgresql+asyncpg://{settings.postgres_user}:'
        f'{settings.postgres_password}@'
        f'{settings.postgres_host}:{settings.postgres_port}/'
        f'{settings.postgres_db}'
    )
