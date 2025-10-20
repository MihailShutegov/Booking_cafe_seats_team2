# Настройка Redis кеширования

## Описание

Система кеширования для эндпоинтов API реализована с использованием:

- **Redis** — высокопроизводительное хранилище ключ-значение
- **Loguru** — единая система логирования для всего проекта
- **Универсальные функции кеширования** — для минимального изменения кода
- **Автоматическая инвалидация** — при изменениях данных
- **Изоляция по пользователям** — разные кеши для разных ролей пользователей

## Компоненты системы

### 1. Redis сервис (`app/core/redis.py`)

- Асинхронное подключение к Redis
- Базовые операции (get/set/delete)
- Удаление по шаблону для инвалидации
- Обработка ошибок подключения
- Логирование через Loguru

### 2. Простое кеширование (`app/core/simple_cache.py`)

- `cache_get_response` — универсальная функция для кеширования GET запросов
- `invalidate_cache` — инвалидация кеша по префиксу
- Готовые функции инвалидации для каждой сущности
- Логирование через Loguru

### 3. Интегрированные эндпоинты

- Кафе (`/cafes/`)
- Акции (`/actions/`)
- Блюда (`/dishes/`)
- Столы (`/cafes/{cafe_id}/tables`)
- Временные слоты (`/cafes/{cafe_id}/time_slots`)

## Конфигурация

### 1. Зависимости

```bash
# requirements.txt
redis>=4.5.0
hiredis>=2.0.0
loguru==0.7.2
```

### 2. Настройки окружения

```bash
# infra/.env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
REDIS_CACHE_TTL=1800        # 30 минут в секундах
```
### 3. Настройки в app/core/config.py
Redis настройки уже интегрированы в конфигурацию приложения:

```python
# Redis настройки
redis_host: str = 'localhost'
redis_port: int = 6379
redis_db: int = 0
redis_password: Optional[str] = None
redis_cache_ttl: int = 1800  # 30 минут в секундах
redis_max_connections: int = 10  # Максимальное количество подключений

@property
def redis_url(self) -> str:
    if self.redis_password:
        return (
            f'redis://:{self.redis_password}@{self.redis_host}:'
            f'{self.redis_port}/{self.redis_db}'
        )
    return f'redis://{self.redis_host}:{self.redis_port}/{self.redis_db}'
```

### 4. Запуск Redis через Docker Compose
```yaml
# infra/docker-compose.yml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - "./redis_data:/data"
  command: redis-server --appendonly yes
  healthcheck:
    test: [ "CMD", "redis-cli", "ping" ]
    interval: 30s
    timeout: 10s
    retries: 5
  restart: unless-stopped
  ```

Запуск всех сервисов:

```bash
cd infra/
docker-compose up -d
```
### Интеграция с приложением
## 1. Инициализация в main.py
```python
from app.core.redis import redis_service

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Инициализация Redis
    await redis_service.init_redis()
    yield
    # Завершение работы Redis
    await redis_service.close_redis()

```
## 2. Добавление кеширования в эндпоинты
Пример для cafes.py:

```python
from app.core.simple_cache import cache_get_response, invalidate_cafes_cache
from loguru import logger

@router.get('/')
async def get_cafes(...):
    async def fetch_cafes():
        # существующая логика получения данных
        return data
    
    cache_key = f"cafes:user_{user.id}:show_all_{show_all}"
    return await cache_get_response(cache_key, fetch_cafes)

@router.post('/')
async def create_cafe(...):
    # создание кафе
    await invalidate_cafes_cache()
    logger.debug("Кеш кафе инвалидирован после создания")
    return cafe
  ```
### Использование в коде
## 1. Кеширование GET запросов
```python
# В конце GET эндпоинта
cache_key = f"prefix:user_{user.id}:param_{param_value}"
return await cache_get_response(cache_key, data_fetching_function)
```
### 2. Инвалидация при изменениях
```python
# После успешного POST/PATCH/DELETE
await invalidate_cafes_cache()  # или другая соответствующая функция
```

### 3. Доступные функции инвалидации
invalidate_cafes_cache() — кафе

invalidate_actions_cache() — акции

invalidate_dishes_cache() — блюда

invalidate_tables_cache() — столы

invalidate_timeslots_cache() — временные слоты

## Структура ключей кеширования
``` text
cafes:user_{id}:show_all_{bool}              # список кафе
cafe:{id}:user_{id}                          # конкретное кафе
actions:user_{id}:show_all_{bool}:cafe_{id}  # акции
dishes:user_{id}:show_all_{bool}:cafe_{id}   # блюда
tables:user_{id}:cafe_{id}:show_all_{bool}   # столы
timeslots:user_{id}:cafe_{id}                # временные слоты
```

## Тестирование
### Запуск тестового окружения
```bash
# Запуск всех сервисов
cd infra/
docker-compose up -d

# Проверка статуса Redis
docker-compose exec redis redis-cli ping

# Просмотр логов Redis
docker-compose logs redis -f
```

### Пример тестового скрипта
```python
import asyncio
from app.core.redis import redis_service

async def test_redis_connection():
    await redis_service.init_redis()
    
    # Тестовые операции
    await redis_service.set("test_key", {"data": "test_value"})
    result = await redis_service.get("test_key")
    print(f"Test result: {result}")
    
    await redis_service.close_redis()

if __name__ == "__main__":
    asyncio.run(test_redis_connection())
```
## Мониторинг и отладка

### Просмотр логов
```bash
# Логи Redis
docker-compose logs redis

# Логи приложения с кешированием
docker-compose logs app | grep -E "(Redis|Кеш)"
```
### Команды для Redis
```bash
# Подключение к Redis CLI
docker-compose exec redis redis-cli

# Просмотр всех ключей
KEYS *

# Мониторинг операций в реальном времени
MONITOR

# Статистика
INFO stats
INFO memory