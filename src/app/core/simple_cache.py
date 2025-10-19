"""Простое кеширование для эндпоинтов."""

import inspect
import logging
from typing import Any, Callable

from app.core.redis import redis_service

logger = logging.getLogger(__name__)


async def cache_get_response(
    cache_key: str,
    data_func: Callable[[], Any],
    ttl: int = 1800,
) -> Any:
    """Универсальная функция для кеширования GET запросов.

    Использование:
    data = await cache_get_response('cafes_list', lambda: get_cafes_from_db())
    """
    # Пытаемся получить из кеша
    cached_data = await redis_service.get(cache_key)
    if cached_data is not None:
        logger.debug(f'Кеш попадание для ключа: {cache_key}')
        return cached_data

    logger.debug(f'Кеш промах для ключа: {cache_key}')

    # Получаем данные из функции
    try:
        if inspect.iscoroutinefunction(data_func):
            # Если это асинхронная функция
            data = await data_func()
        elif hasattr(data_func, '__await__'):
            # Если это корутина
            data = await data_func
        else:
            # Если это обычная функция
            data = data_func()
    except Exception as e:
        logger.error(f'Ошибка при выполнении data_func: {e}')
        raise

    # Сохраняем в кеш
    await redis_service.set(cache_key, data, ttl=ttl)
    logger.debug(f'Данные закешированы для ключа: {cache_key}')

    return data


async def invalidate_cache(prefix: str) -> None:
    """Универсальная функция для инвалидации кеша.

    Использование:
    await invalidate_cache('cafes')
    """
    pattern = f'{prefix}:*'
    success = await redis_service.delete_pattern(pattern)
    if success:
        logger.debug(f'Кеш инвалидирован для паттерна: {pattern}')
    else:
        logger.warning(
            f'Не удалось инвалидировать кеш для паттерна: {pattern}',
        )


async def invalidate_multiple_cache(*prefixes: str) -> None:
    """Инвалидировать несколько префиксов за раз.

    Использование:
    await invalidate_multiple_cache('cafes', 'cafe')
    """
    for prefix in prefixes:
        await invalidate_cache(prefix)


# Готовые функции для разных сущностей
async def invalidate_cafes_cache() -> None:
    """Инвалидировать кеш кафе."""
    await invalidate_multiple_cache('cafes', 'cafe')


async def invalidate_actions_cache() -> None:
    """Инвалидировать кеш акций."""
    await invalidate_multiple_cache('actions', 'action')


async def invalidate_dishes_cache() -> None:
    """Инвалидировать кеш блюд."""
    await invalidate_multiple_cache('dishes', 'dish')


async def invalidate_tables_cache() -> None:
    """Инвалидировать кеш столов."""
    await invalidate_multiple_cache('tables', 'table')


async def invalidate_timeslots_cache() -> None:
    """Инвалидировать кеш временных слотов."""
    await invalidate_multiple_cache('timeslots', 'timeslot')


async def clear_all_cache() -> None:
    """Очистить весь кеш (для тестов)."""
    await redis_service.delete_pattern('*')
    logger.info('Весь кеш очищен')
