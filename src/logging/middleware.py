import time
from typing import Callable

import jwt
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.config import settings
from src.core.db import get_async_session
from src.models.user import User
from src.logging import get_logger
from src.logging.decorators import log_http_request


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware для логирования HTTP запросов."""

    def __init__(self, app):
        super().__init__(app)
        self.logger = get_logger('http_requests')

    async def dispatch(
        self,
        request: Request,
        call_next: Callable
    ) -> Response:
        """Обрабатывает HTTP запрос и логирует его."""
        start_time = time.time()

        user_info = await self._extract_user_info(request)

        log_http_request(
            request.method,
            str(request.url.path),
            user_info
        )

        try:
            response = await call_next(request)

            # Вычисляем время выполнения
            process_time = time.time() - start_time

            # Логируем успешный ответ
            self.logger.info(
                f'HTTP {request.method} {request.url.path} - '
                f'Статус: {response.status_code}, '
                f'Время: {process_time:.3f}s - '
                f'Пользователь: {user_info.get("username", "SYSTEM")} '
                f'(ID: {user_info.get("id", "SYSTEM")})'
            )

            return response

        except Exception as e:
            # Логируем ошибку
            process_time = time.time() - start_time

            self.logger.error(
                f'Ошибка HTTP {request.method} {request.url.path} - '
                f'Время: {process_time:.3f}s, '
                f'Ошибка: {str(e)} - '
                f'Пользователь: {user_info.get("username", "SYSTEM")} '
                f'(ID: {user_info.get("id", "SYSTEM")})'
            )

            raise

    async def _extract_user_info(self, request: Request) -> dict:
        """Извлекает информацию о пользователе из запроса."""
        user_info = {'username': 'SYSTEM', 'id': 'SYSTEM'}

        # Пытаемся извлечь информацию из заголовка Authorization
        auth_header = request.headers.get('Authorization')
        self.logger.info(f'Authorization header: {auth_header}')

        if auth_header and auth_header.startswith('Bearer '):
            try:
                # Извлекаем токен из заголовка
                token = auth_header.split(' ')[1]

                # Декодируем JWT токен
                payload = jwt.decode(
                    token,
                    settings.secret,
                    algorithms=['HS256']
                )
                self.logger.info(f'JWT payload: {payload}')

                # Извлекаем информацию о пользователе
                user_id = payload.get('sub')
                if user_id:
                    user_info['id'] = str(user_id)
                    # Получаем username из БД
                    db_user = await self._get_user_from_db(str(user_id))
                    user_info['username'] = db_user['username']
                    self.logger.info(f'User info from DB: {db_user}')

            except (
                jwt.InvalidTokenError,
                jwt.ExpiredSignatureError,
                KeyError
            ):
                # Если токен невалидный или истек, оставляем SYSTEM
                pass

        return user_info

    async def _get_user_from_db(self, user_id: str) -> dict:
        """Получает информацию о пользователе из базы данных."""
        try:
            async for session in get_async_session():
                from sqlalchemy import select
                result = await session.execute(
                    select(User).where(User.id == int(user_id))
                )
                user = result.scalar_one_or_none()
                if user:
                    return {
                        'username': user.username,
                        'id': str(user.id)
                    }
        except Exception as e:
            self.logger.debug(f'Ошибка получения пользователя из БД: {e}')
        return {'username': f'user_{user_id}', 'id': user_id}
