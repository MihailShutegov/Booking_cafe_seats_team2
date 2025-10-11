import traceback
from datetime import datetime, timezone
from typing import AsyncGenerator, Optional

from fastapi import HTTPException, status
from sqlalchemy import Boolean, Column, DateTime, Integer
from sqlalchemy.exc import (
    IntegrityError,
    OperationalError,
    ProgrammingError,
    SQLAlchemyError,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import (
    Mapped,
    declarative_base,
    declared_attr,
    mapped_column,
    sessionmaker,
)

from app.core.config import get_async_db_url


def utcnow() -> datetime:
    """Возвращает текущее UTC-время с tzinfo."""
    return datetime.now(timezone.utc)


class PreBase:
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    id = Column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )


Base = declarative_base(cls=PreBase)

engine = create_async_engine(get_async_db_url())

AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class DatabaseSessionManager:
    """Контекстный менеджер для безопасной работы с базой данных.

    Автоматически обрабатывает ошибки БД, выполняет rollback при ошибках,
    логирует операции и предоставляет понятные HTTP ошибки.
    """

    def __init__(self):
        self.session: Optional[AsyncSession] = None
        self._logger = None

    @property
    def logger(self):
        """Ленивая инициализация логгера для избежания циклических импортов."""
        if self._logger is None:
            from app.logging import get_logger
            self._logger = get_logger('database_session')
        return self._logger

    async def __aenter__(self) -> AsyncSession:
        """Создание новой сессии БД."""
        self.session = AsyncSessionLocal()
        self.logger.debug('Создана новая сессия БД')
        return self.session

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Закрытие сессии с обработкой ошибок."""
        if not self.session:
            return

        try:
            if exc_type is None:
                await self.session.commit()
                self.logger.debug('Транзакция успешно закоммичена')
            elif exc_type is GeneratorExit:
                await self.session.commit()
                self.logger.debug(
                    'Транзакция закоммичена (завершение генератора)'
                )
            else:
                await self.session.rollback()
                self.logger.warning(
                    f'Транзакция откачена из-за ошибки: '
                    f'{exc_type.__name__}: {exc_val}'
                )

                # Обрабатываем специфичные ошибки БД
                if issubclass(exc_type, SQLAlchemyError):
                    self._handle_database_error(exc_type, exc_val, exc_tb)

        except Exception as session_error:
            self.logger.error(
                f'Ошибка при закрытии сессии БД: {session_error}'
            )
        finally:
            await self.session.close()
            self.logger.debug('Сессия БД закрыта')

    def _handle_database_error(self, exc_type, exc_val, exc_tb):
        """Обрабатывает ошибки БД и преобразует их в HTTP исключения."""
        error_traceback = traceback.format_exception(
            exc_type, exc_val, exc_tb
        )
        error_traceback_str = ''.join(error_traceback)

        self.logger.error(
            f'Ошибка БД: {exc_type.__name__}: {exc_val}\n'
            f'Traceback: {error_traceback_str}'
        )

        # Преобразуем ошибки БД в понятные HTTP ошибки
        if issubclass(exc_type, IntegrityError):
            # Ошибки целостности (дублирование ключей,
            # нарушение внешних ключей)
            error_msg = (
                str(exc_val.orig) if hasattr(exc_val, 'orig')
                else str(exc_val)
            )

            # Определяем тип ошибки целостности
            if ('unique' in error_msg.lower() or
                    'duplicate' in error_msg.lower()):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        'Нарушение уникальности данных. Возможно, '
                        'запись с такими данными уже существует.'
                    )
                )
            elif 'foreign key' in error_msg.lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        'Нарушение связности данных. Ссылка на '
                        'несуществующую запись.'
                    )
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='Нарушение целостности данных.'
                )

        elif issubclass(exc_type, OperationalError):
            # Ошибки подключения к БД, таймауты
            self.logger.critical(f'Критическая ошибка БД: {exc_val}')
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    'Сервис базы данных временно недоступен. '
                    'Попробуйте позже.'
                )
            )

        elif issubclass(exc_type, ProgrammingError):
            # Ошибки в SQL запросах
            self.logger.error(f'Ошибка программирования БД: {exc_val}')
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail='Внутренняя ошибка сервера при выполнении запроса.'
            )

        else:
            # Другие ошибки SQLAlchemy
            self.logger.error(f'Неизвестная ошибка БД: {exc_val}')
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail='Ошибка при работе с базой данных.'
            )


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Получить асинхронную сессию БД с автоматической обработкой ошибок.

    Yields:
        AsyncSession: Сессия БД с автоматической обработкой ошибок,
                     rollback и логированием.
    """
    async with DatabaseSessionManager() as session:
        yield session
