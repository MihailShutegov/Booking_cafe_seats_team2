import json
from typing import Any, Optional
from uuid import UUID

from loguru import logger
from redis.asyncio import ConnectionPool, Redis

from app.core.config import settings


class RedisService:
    """Сервис для работы с Redis кешированием."""

    def __init__(self) -> None:
        """Инициализировать сервис Redis."""
        self.redis: Optional[Redis] = None
        self.pool: Optional[ConnectionPool] = None

    async def init_redis(self) -> None:
        """Инициализировать подключение к Redis."""
        try:
            self.pool = ConnectionPool.from_url(
                settings.redis_url,
                encoding='utf-8',
                decode_responses=True,
                max_connections=settings.redis_max_connections,
            )
            self.redis = Redis(connection_pool=self.pool)

            # Проверяем подключение
            await self.redis.ping()
            logger.info('Redis подключен успешно')

        except Exception as e:
            logger.error(f'Ошибка подключения к Redis: {e}')
            self.redis = None

    async def close_redis(self) -> None:
        """Закрыть подключение к Redis."""
        if self.redis:
            await self.redis.close()
            await self.redis.connection_pool.disconnect()
            logger.info('Redis отключен')

    def _serialize_value(self, value: Any) -> str:
        """Сериализовать значение в JSON с поддержкой UUID и datetime."""
        try:
            return json.dumps(value, default=self._json_serializer)
        except Exception as e:
            logger.error(f'Ошибка сериализации: {e}')
            raise

    def _deserialize_value(self, value: str) -> Any:
        """Десериализовать значение из JSON строки."""
        try:
            return json.loads(value)
        except Exception as e:
            logger.error(f'Ошибка десериализации: {e}')
            return None

    def _json_serializer(self, obj: Any) -> Any:
        """Кастомный сериализатор для JSON с поддержкой SQLAlchemy объектов."""
        if isinstance(obj, UUID):
            return str(obj)
        # Обработка Decimal объектов
        if hasattr(obj, 'quantize'):  # Decimal имеет метод quantize
            return float(obj)
        if hasattr(obj, 'isoformat'):
            # Для datetime и других объектов с isoformat
            return obj.isoformat()
        # Обработка SQLAlchemy объектов
        if hasattr(obj, '_sa_instance_state'):
            # Это SQLAlchemy объект - извлекаем только публичные атрибуты
            return {key: value for key, value in obj.__dict__.items()
                    if not key.startswith('_')}
        # Обработка mappingproxy и подобных объектов
        if hasattr(obj, 'keys') and hasattr(obj, 'values'):
            try:
                return dict(obj)
            except (TypeError, ValueError):
                # Если не удается преобразовать в dict, пробуем другие способы
                pass
        if hasattr(obj, '__dict__'):
            # Для объектов, которые можно преобразовать в dict
            return obj.__dict__
        raise TypeError(f'Object of type {type(obj)} is not JSON serializable')

    async def get(self, key: str) -> Optional[Any]:
        """Получить значение по ключу."""
        if not self.redis:
            logger.debug(
                f'Redis не подключен, пропускаем кеш для ключа: {key}'
            )
            return None

        try:
            logger.debug(
                f'Попытка получить данные из кеша по ключу: {key}'
            )
            value = await self.redis.get(key)
            if value:
                logger.info(
                    f'✅ КЕШ ПОПАДАНИЕ: данные найдены в кеше для ключа: {key}'
                )
                return self._deserialize_value(value)
            else:
                logger.debug(
                    f'❌ КЕШ ПРОМАХ: данные не найдены в кеше для ключа: {key}'
                )
                return None
        except Exception as e:
            logger.error(
                f'Ошибка получения из Redis для ключа {key}: {e}'
            )
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> bool:
        """Установить значение по ключу."""
        if not self.redis:
            logger.debug(
                f'Redis не подключен, пропускаем сохранение для ключа: {key}'
            )
            return False

        try:
            if ttl is None:
                ttl = settings.redis_cache_ttl

            logger.debug(
                f'Сохранение данных в кеш для ключа: {key} (TTL: {ttl}s)'
            )
            serialized_value = self._serialize_value(value)
            await self.redis.set(key, serialized_value, ex=ttl)
            logger.info(
                f'💾 КЕШ СОХРАНЕН: данные сохранены в кеш для ключа: {key}'
            )
            return True
        except Exception as e:
            logger.error(
                f'Ошибка записи в Redis для ключа {key}: {e}'
            )
            return False

    async def delete(self, key: str) -> bool:
        """Удалить значение по ключу."""
        if not self.redis:
            logger.debug(
                f'Redis не подключен, пропускаем удаление ключа: {key}'
            )
            return False

        try:
            logger.debug(f'Удаление ключа из кеша: {key}')
            await self.redis.delete(key)
            logger.info(f'🗑️ КЕШ УДАЛЕН: ключ {key} удален из кеша')
            return True
        except Exception as e:
            logger.error(
                f'Ошибка удаления из Redis для ключа {key}: {e}'
            )
            return False

    async def delete_pattern(self, pattern: str) -> bool:
        """Удалить все ключи по шаблону."""
        if not self.redis:
            logger.debug(
                f'Redis не подключен, пропускаем удаление: {pattern}'
            )
            return False

        try:
            logger.debug(f'Поиск ключей по шаблону: {pattern}')
            keys = await self.redis.keys(pattern)
            if keys:
                logger.info(
                    f'🗑️ КЕШ ОЧИСТКА: найдено {len(keys)} '
                    f'ключей по шаблону {pattern}'
                )
                await self.redis.delete(*keys)
                logger.info(f'✅ КЕШ ОЧИЩЕН: удалено {len(keys)} ключей')
            else:
                logger.debug(
                    f'❌ КЕШ ПУСТ: ключи по шаблону {pattern} не найдены'
                )
            return True
        except Exception as e:
            logger.error(
                f'Ошибка удаления по шаблону {pattern}: {e}'
            )
            return False

    async def exists(self, key: str) -> bool:
        """Проверить существование ключа."""
        if not self.redis:
            return False

        try:
            return await self.redis.exists(key) == 1
        except Exception as e:
            logger.error(f'Ошибка проверки ключа: {e}')
            return False


# Глобальный экземпляр сервиса
redis_service = RedisService()
