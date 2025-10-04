import traceback
from typing import Any, Dict, Optional

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.logging import get_logger


class ErrorHandler:
    """Класс для обработки и логирования ошибок."""

    def __init__(self):
        self.logger = get_logger('error_handler')

    async def handle_http_exception(
        self,
        request: Request,
        exc: HTTPException,
        user_info: Optional[Dict[str, Any]] = None,
    ) -> JSONResponse:
        """Обрабатывает HTTP исключения с логированием."""
        username = (
            user_info.get('username', 'SYSTEM') if user_info else 'SYSTEM'
            )
        user_id = user_info.get('id', 'SYSTEM') if user_info else 'SYSTEM'

        self.logger.error(
            f'HTTP ошибка {exc.status_code}: {exc.detail} - '
            f'Путь: {request.url.path}, '
            f'Метод: {request.method}, '
            f'Пользователь: {username} (ID: {user_id})',
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                'detail': exc.detail,
                'status_code': exc.status_code,
                'path': str(request.url.path),
            },
        )

    async def handle_general_exception(
        self,
        request: Request,
        exc: Exception,
        user_info: Optional[Dict[str, Any]] = None,
    ) -> JSONResponse:
        """Обрабатывает общие исключения с детальным логированием."""
        username = (
            user_info.get('username', 'SYSTEM') if user_info else 'SYSTEM'
            )
        user_id = user_info.get('id', 'SYSTEM') if user_info else 'SYSTEM'

        # Получаем полный traceback
        tb = traceback.format_exc()

        self.logger.error(
            f'Необработанная ошибка: {str(exc)} - '
            f'Путь: {request.url.path}, '
            f'Метод: {request.method}, '
            f'Пользователь: {username} (ID: {user_id}) - '
            f'Traceback: {tb}',
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                'detail': 'Внутренняя ошибка сервера',
                'status_code': 500,
                'path': str(request.url.path),
            },
        )

    def log_validation_error(
        self,
        field: str,
        value: Any,
        error_message: str,
        user_info: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Логирует ошибки валидации."""
        username = (
            user_info.get('username', 'SYSTEM') if user_info else 'SYSTEM'
            )
        user_id = user_info.get('id', 'SYSTEM') if user_info else 'SYSTEM'

        self.logger.warning(
            f'Ошибка валидации поля {field}: {error_message} - '
            f'Значение: {value}, '
            f'Пользователь: {username} (ID: {user_id})',
        )

    def log_database_error(
        self,
        operation: str,
        table: str,
        error: Exception,
        user_info: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Логирует ошибки базы данных."""
        username = (
            user_info.get('username', 'SYSTEM') if user_info else 'SYSTEM'
            )
        user_id = user_info.get('id', 'SYSTEM') if user_info else 'SYSTEM'

        self.logger.error(
            f'Ошибка базы данных при {operation} в таблице {table}: '
            f'{str(error)} - '
            f'Пользователь: {username} (ID: {user_id}) - '
            f'Traceback: {traceback.format_exc()}',
        )

    def log_authentication_error(
        self,
        username: str,
        error_type: str,
        additional_info: str = '',
    ) -> None:
        """Логирует ошибки аутентификации."""
        self.logger.warning(
            f'Ошибка аутентификации для пользователя {username}: '
            f'{error_type} - {additional_info}',
        )

    def log_authorization_error(
        self,
        username: str,
        user_id: str,
        required_permission: str,
        resource: str,
    ) -> None:
        """Логирует ошибки авторизации."""
        self.logger.warning(
            f'Ошибка авторизации: пользователь {username} (ID: {user_id}) '
            f'пытался получить доступ к {resource} без разрешения '
            f'{required_permission}',
        )


error_handler = ErrorHandler()
