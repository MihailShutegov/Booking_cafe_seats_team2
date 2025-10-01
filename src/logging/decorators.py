import functools
import inspect
from typing import Any, Callable, Optional

from src.logging import get_logger


def log_user_action(
    action: str,
    entity_type: str = '',
    include_params: bool = True
):
    """
    Декоратор для логирования действий пользователя.

    Args:
        action: Описание действия (например, 'создание', 'обновление')
        entity_type: Тип сущности (например, 'пользователь', 'заказ')
        include_params: Включать ли параметры в лог
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            logger = get_logger('user_actions')

            # Извлекаем информацию о пользователе из аргументов
            user_info = _extract_user_info(args, kwargs)
            username = user_info.get('username', 'SYSTEM')
            user_id = user_info.get('id', 'SYSTEM')

            # Формируем описание действия
            entity_desc = f' {entity_type}' if entity_type else ''
            action_desc = f'{action}{entity_desc}'

            # Логируем начало действия
            logger.info(
                f'Пользователь {username} (ID: {user_id}) начал {action_desc}'
            )

            try:
                result = await func(*args, **kwargs)

                # Логируем успешное завершение
                if include_params and result:
                    logger.info(
                        f'Пользователь {username} (ID: {user_id}) успешно '
                        f'выполнил {action_desc}. '
                        f'Результат: {_format_result(result)}'
                    )
                else:
                    logger.info(
                        f'Пользователь {username} (ID: {user_id}) успешно '
                        f'выполнил {action_desc}'
                    )

                return result

            except Exception as e:
                # Логируем ошибку
                logger.error(
                    f'Ошибка при выполнении {action_desc} пользователем '
                    f'{username} (ID: {user_id}): {str(e)}'
                )
                raise

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            logger = get_logger('user_actions')

            # Извлекаем информацию о пользователе из аргументов
            user_info = _extract_user_info(args, kwargs)
            username = user_info.get('username', 'SYSTEM')
            user_id = user_info.get('id', 'SYSTEM')

            # Формируем описание действия
            entity_desc = f' {entity_type}' if entity_type else ''
            action_desc = f'{action}{entity_desc}'

            # Логируем начало действия
            logger.info(
                f'Пользователь {username} (ID: {user_id}) начал {action_desc}'
            )

            try:
                result = func(*args, **kwargs)

                # Логируем успешное завершение
                if include_params and result:
                    logger.info(
                        f'Пользователь {username} (ID: {user_id}) успешно '
                        f'выполнил {action_desc}. '
                        f'Результат: {_format_result(result)}'
                    )
                else:
                    logger.info(
                        f'Пользователь {username} (ID: {user_id}) успешно '
                        f'выполнил {action_desc}'
                    )

                return result

            except Exception as e:
                # Логируем ошибку
                logger.error(
                    f'Ошибка при выполнении {action_desc} пользователем '
                    f'{username} (ID: {user_id}): {str(e)}'
                )
                raise

        # Возвращаем соответствующий wrapper
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


def _extract_user_info(args: tuple, kwargs: dict) -> dict:
    """Извлекает информацию о пользователе из аргументов функции."""
    user_info = {'username': 'SYSTEM', 'id': 'SYSTEM'}

    # Ищем пользователя в аргументах
    for arg in args:
        if hasattr(arg, 'username') and hasattr(arg, 'id'):
            user_info['username'] = getattr(arg, 'username', 'SYSTEM')
            user_info['id'] = getattr(arg, 'id', 'SYSTEM')
            break
        elif hasattr(arg, 'user') and hasattr(arg.user, 'username'):
            user_info['username'] = getattr(arg.user, 'username', 'SYSTEM')
            user_info['id'] = getattr(arg.user, 'id', 'SYSTEM')
            break

    # Ищем пользователя в kwargs
    for key, value in kwargs.items():
        if (key in ['user', 'current_user', 'current'] and
                hasattr(value, 'username')):
            user_info['username'] = getattr(value, 'username', 'SYSTEM')
            user_info['id'] = getattr(value, 'id', 'SYSTEM')
            break

    return user_info


def _format_result(result: Any) -> str:
    """Форматирует результат для логирования."""
    if hasattr(result, 'id'):
        return f'ID: {result.id}'
    elif isinstance(result, dict) and 'id' in result:
        return f'ID: {result["id"]}'
    elif isinstance(result, (str, int, float)):
        return str(result)
    else:
        return 'выполнено'


def log_http_request(method: str, path: str, user_info: Optional[dict] = None):
    """
    Логирует HTTP запрос.

    Args:
        method: HTTP метод
        path: Путь запроса
        user_info: Информация о пользователе
    """
    logger = get_logger('http_requests')

    if user_info:
        username = user_info.get('username', 'SYSTEM')
        user_id = user_info.get('id', 'SYSTEM')
        logger.info(
            f'HTTP {method} {path} - Пользователь: {username} '
            f'(ID: {user_id})'
        )
    else:
        logger.info(f'HTTP {method} {path} - Пользователь: SYSTEM')


def log_database_operation(
    operation: str,
    table: str,
    record_id: Optional[int] = None,
    user_info: Optional[dict] = None
):
    """
    Логирует операцию с базой данных.

    Args:
        operation: Тип операции (создание, обновление, удаление, чтение)
        table: Название таблицы
        record_id: ID записи
        user_info: Информация о пользователе
    """
    logger = get_logger('database_operations')

    if user_info:
        username = user_info.get('username', 'SYSTEM')
        user_id = user_info.get('id', 'SYSTEM')
        record_info = f' с ID {record_id}' if record_id else ''
        logger.info(
            f'Пользователь {username} (ID: {user_id}) выполнил {operation} '
            f'записи в таблице {table}{record_info}'
        )
    else:
        record_info = f' с ID {record_id}' if record_id else ''
        logger.info(
            f'SYSTEM выполнил {operation} записи в таблице '
            f'{table}{record_info}'
        )
