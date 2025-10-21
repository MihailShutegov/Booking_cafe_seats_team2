# Руководство по использованию Docker Compose

## Сценарии запуска

### 🚀 **Для работы с локальной БД (рекомендуется для разработки)**

```bash
# Запуск RabbitMQ, Flower и Redis (БЕЗ БД)
cd infra
docker-compose up -d

# Или явно указать сервисы
docker-compose up -d rabbitmq flower redis
```

**Что запустится:**
- ✅ RabbitMQ (порт 5672, 15672)
- ✅ Flower (порт 5555)
- ✅ Redis (порт 6379)
- ❌ PostgreSQL (НЕ запустится)

### 🗄️ **Для работы с Docker БД**

```bash
# Запуск ВСЕХ сервисов включая БД
cd infra
docker-compose --profile database up -d
```

**Что запустится:**
- ✅ PostgreSQL (порт 15432)
- ✅ RabbitMQ (порт 5672, 15672)
- ✅ Flower (порт 5555)
- ✅ Redis (порт 6379)

## Команды управления

### Запуск сервисов:
```bash
# Только Celery инфраструктура
docker-compose up -d

# Все сервисы включая БД
docker-compose --profile database up -d

# Конкретные сервисы
docker-compose up -d rabbitmq flower redis
```

### Остановка сервисов:
```bash
# Остановить все запущенные сервисы
docker-compose down

# Остановить конкретные сервисы
docker-compose stop rabbitmq flower redis
```

### Просмотр статуса:
```bash
# Статус всех сервисов
docker-compose ps

# Логи сервисов
docker-compose logs rabbitmq
docker-compose logs flower
docker-compose logs redis
```

## Проверка работоспособности

### RabbitMQ:
```bash
# Проверка статуса
docker exec -it infra-rabbitmq-1 rabbitmq-diagnostics ping

# Веб-интерфейс: http://localhost:15672
# Логин: admin, Пароль: admin123
```

### Flower:
```bash
# Веб-интерфейс: http://localhost:5555
# Мониторинг Celery задач
```

### Redis:
```bash
# Проверка статуса
docker exec -it infra-redis-1 redis-cli ping
# Ответ: PONG

# Подключение к Redis CLI
docker exec -it infra-redis-1 redis-cli

# Просмотр всех ключей
KEYS *

# Мониторинг операций в реальном времени
MONITOR

# Статистика
INFO stats
INFO memory

# Порт: 6379
```

### PostgreSQL (если запущен):
```bash
# Проверка подключения
docker exec -it infra-db-1 pg_isready -U postgres

# Веб-интерфейс: localhost:15432
```

## Переменные окружения

Убедитесь, что в файле `infra/.env` настроены:

```env
# RabbitMQ
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
REDIS_CACHE_TTL=1800

# PostgreSQL (если используется)
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=cafe_reservation
```

## Типичные сценарии

### 🔧 **Разработка с локальной БД:**
```bash
# 1. Запуск инфраструктуры
cd infra && docker-compose up -d

# 2. Запуск Celery Worker (ВАЖНО: активировать venv!)
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src && python scripts/celery_worker.py

# 3. Запуск FastAPI
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

### 🐳 **Полностью в Docker:**
```bash
# 1. Запуск всех сервисов
cd infra && docker-compose --profile database up -d

# 2. Запуск Celery Worker (ВАЖНО: активировать venv!)
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src && python scripts/celery_worker.py

# 3. Запуск FastAPI
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

### 🧪 **Тестирование:**
```bash
# 1. Запуск только RabbitMQ
cd infra && docker-compose up -d rabbitmq

# 2. Тестирование задач
cd ../src && python scripts/test_celery_tasks.py
```

## Устранение проблем

### Порт занят:
```bash
# Проверить, что использует порт
lsof -i :5672  # RabbitMQ
lsof -i :5555  # Flower
lsof -i :6379  # Redis
lsof -i :15432 # PostgreSQL

# Остановить конфликтующие сервисы
docker-compose down
```

### Сервис не запускается:
```bash
# Проверить логи
docker-compose logs [service_name]

# Пересоздать контейнеры
docker-compose down
docker-compose up -d --force-recreate
```

### Очистка данных:
```bash
# Удалить все данные (ОСТОРОЖНО!)
docker-compose down -v
docker system prune -f
```

## Заключение

Теперь у вас есть гибкая система запуска Docker сервисов:

- **Для разработки**: `docker-compose up -d` (RabbitMQ + Flower + Redis, без БД)
- **Для продакшена**: `docker-compose --profile database up -d` (все сервисы включая БД)
- **Для тестирования**: `docker-compose up -d rabbitmq redis` (брокер + кеш)

**Доступные сервисы:**
- **RabbitMQ** (порт 5672, 15672) - брокер сообщений для Celery
- **Flower** (порт 5555) - мониторинг Celery задач
- **Redis** (порт 6379) - кеширование API ответов
- **PostgreSQL** (порт 15432) - основная база данных

Все сервисы остаются в одном файле, но запускаются по необходимости! 🚀
