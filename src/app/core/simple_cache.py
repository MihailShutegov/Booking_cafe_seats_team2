"""Простое кеширование для эндпоинтов."""

import inspect
from typing import Any, Callable

from loguru import logger

from app.core.redis import redis_service


async def cache_get_response(
    cache_key: str,
    data_func: Callable[[], Any],
    ttl: int = 1800,
) -> Any:
    """Универсальная функция для кеширования GET запросов.

    Использование:
    data = await cache_get_response('cafes_list', lambda: get_cafes_from_db())
    """
    logger.debug(f'🔍 ПОИСК В КЕШЕ: ищем данные для ключа: {cache_key}')
    # Пытаемся получить из кеша
    cached_data = await redis_service.get(cache_key)
    if cached_data is not None:
        logger.info(
            f'⚡ КЕШ HIT: данные загружены из кеша для ключа: {cache_key}',
        )
        return cached_data

    logger.info(
        f'💾 КЕШ MISS: данные не найдены в кеше, '
        f'загружаем из БД для ключа: {cache_key}',
    )

    # Получаем данные из функции
    try:
        logger.debug(
            f'🔄 ЗАГРУЗКА ИЗ БД: выполняется функция для ключа: {cache_key}',
        )
        if inspect.iscoroutinefunction(data_func):
            # Если это асинхронная функция
            data = await data_func()
        elif hasattr(data_func, '__await__'):
            # Если это корутина
            data = await data_func
        else:
            # Если это обычная функция
            data = data_func()
        logger.debug(
            f'✅ БД ЗАГРУЗКА: данные успешно загружены '
            f'из БД для ключа: {cache_key}',
        )
    except Exception as e:
        logger.error(
            f'❌ ОШИБКА БД: ошибка при загрузке данных '
            f'из БД для ключа {cache_key}: {e}',
        )
        raise

    # Сохраняем в кеш
    logger.debug(
        f'💾 СОХРАНЕНИЕ В КЕШ: сохраняем данные в кеш для ключа: '
        f'{cache_key} (TTL: {ttl}s)',
    )
    await redis_service.set(cache_key, data, ttl=ttl)

    return data


async def invalidate_cache(prefix: str) -> None:
    """Универсальная функция для инвалидации кеша.

    Использование:
    await invalidate_cache('cafes')
    """
    pattern = f'{prefix}:*'
    logger.info(
        f'🗑️ ИНВАЛИДАЦИЯ КЕША: начинаем очистку кеша по паттерну: {pattern}',
    )
    success = await redis_service.delete_pattern(pattern)
    if success:
        logger.info(
            f'✅ КЕШ ИНВАЛИДИРОВАН: кеш успешно очищен для паттерна: {pattern}',
        )
    else:
        logger.warning(
            f'⚠️ ОШИБКА ИНВАЛИДАЦИИ: '
            f'не удалось инвалидировать кеш для паттерна: {pattern}',
        )


async def invalidate_multiple_cache(*prefixes: str) -> None:
    """Инвалидировать несколько префиксов за раз.

    Использование:
    await invalidate_multiple_cache('cafes', 'cafe')
    """
    logger.info(
        f'🗑️ МАССОВАЯ ИНВАЛИДАЦИЯ: '
        f'начинаем очистку кеша для префиксов: {prefixes}',
    )
    for prefix in prefixes:
        await invalidate_cache(prefix)
    logger.info(
        f'✅ МАССОВАЯ ИНВАЛИДАЦИЯ ЗАВЕРШЕНА: '
        f'очистка кеша для префиксов {prefixes} завершена',
    )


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
    logger.warning('🧹 ПОЛНАЯ ОЧИСТКА КЕША: начинаем очистку всего кеша')
    await redis_service.delete_pattern('*')
    logger.warning('✅ ПОЛНАЯ ОЧИСТКА ЗАВЕРШЕНА: весь кеш очищен')
