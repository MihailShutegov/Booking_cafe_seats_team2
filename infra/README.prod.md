# Production Deployment Guide

## Обзор

Этот документ описывает процесс развертывания системы бронирования кафе в production окружении с использованием Docker Compose.

## Архитектура

Производственная среда включает следующие сервисы:

- **PostgreSQL 17** - основная база данных
- **PgAdmin** - веб-интерфейс для управления PostgreSQL
- **Redis 7** - кэширование и хранилище сессий
- **RabbitMQ 3.13** - брокер сообщений для Celery
- **Backend (FastAPI)** - основное API приложение
- **Celery Worker** - обработка фоновых задач
- **Flower** - мониторинг Celery
- **Nginx** - веб-сервер для раздачи media файлов и проксирования

## Предварительные требования

- Docker Engine 20.10+
- Docker Compose 2.0+
- Минимум 4GB свободной RAM
- Минимум 10GB свободного места на диске

## Быстрый старт

### 1. Настройка переменных окружения

Скопируйте файл `.env.example` в `.env` и настройте переменные:

```bash
cd infra
cp .env.example .env
```

Отредактируйте `.env` файл, установив безопасные пароли и другие параметры:

```env
# Application Settings
SECRET=your-secret-key-here
FIRST_SUPERUSER_EMAIL=admin@example.com
FIRST_SUPERUSER_PASSWORD=StrongPassword123!

# PostgreSQL Database
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=strong-db-password
POSTGRES_DB=cafe_reservation_system

# PgAdmin
PGADMIN_DEFAULT_EMAIL=admin@admin.com
PGADMIN_DEFAULT_PASSWORD=secure-pgadmin-password
PGADMIN_PORT=5050

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=redis-password-optional
REDIS_DB=0

# RabbitMQ
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=secure-rabbitmq-password

# Celery
CELERY_BROKER_URL=amqp://admin:secure-rabbitmq-password@rabbitmq:5672//

# Flower
FLOWER_PORT=5555
FLOWER_USER=admin
FLOWER_PASSWORD=secure-flower-password

# Nginx
NGINX_PORT=80
```

### 2. Запуск приложения

```bash
cd infra
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Проверка статуса

```bash
docker-compose -f docker-compose.prod.hub.yml ps
```

Все сервисы должны быть в статусе `Up` или `Up (healthy)`.

### 4. Просмотр логов

```bash
# Все сервисы
docker-compose -f docker-compose.prod.yml logs -f

# Конкретный сервис
docker-compose -f docker-compose.prod.yml logs -f backend
docker-compose -f docker-compose.prod.yml logs -f celery_worker
```

## Доступ к сервисам

После успешного запуска сервисы доступны по следующим адресам:

- **API документация**: http://localhost/docs
- **ReDoc**: http://localhost/redoc
- **PgAdmin**: http://localhost:5050
- **RabbitMQ Management**: http://localhost:15672
- **Flower (Celery monitoring)**: http://localhost:5555
- **Media files**: http://localhost/media/

## Миграции базы данных

Миграции выполняются автоматически при запуске backend контейнера через `entrypoint.sh`.

Для ручного запуска миграций:

```bash
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head
```

Для отката миграций:

```bash
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade -1
```

## Управление сервисами

### Остановка всех сервисов

```bash
docker-compose -f docker-compose.prod.yml down
```

### Остановка с удалением volumes (ОСТОРОЖНО!)

```bash
docker-compose -f docker-compose.prod.yml down -v
```

### Перезапуск конкретного сервиса

```bash
docker-compose -f docker-compose.prod.yml restart backend
```

### Пересборка после изменения кода

```bash
docker-compose -f docker-compose.prod.yml up -d --build backend celery_worker
```

## Мониторинг

### Проверка здоровья сервисов

```bash
# Nginx health check
curl http://localhost/health

# Проверка состояния контейнеров
docker-compose -f docker-compose.prod.yml ps
```

### Мониторинг ресурсов

```bash
docker stats
```

## Backup и восстановление

### Backup базы данных

```bash
docker-compose -f docker-compose.prod.yml exec db pg_dump -U postgres cafe_reservation_system > backup_$(date +%Y%m%d_%H%M%S).sql
```

### Восстановление базы данных

```bash
docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres cafe_reservation_system < backup_20241022_120000.sql
```

### Backup volumes

```bash
# Создание backup всех volumes
docker run --rm \
  -v infra_postgres_data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

## Обновление приложения

1. Остановите текущую версию:
```bash
docker-compose -f docker-compose.prod.yml down
```

2. Получите последние изменения из репозитория:
```bash
git pull origin main
```

3. Пересоберите и запустите контейнеры:
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

## Настройка production окружения

### Изменение количества workers

По умолчанию FastAPI запускается с 4 workers. Для изменения отредактируйте `infra/entrypoint.sh`:

```bash
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 8 --log-level info
```

### Настройка Nginx

Для кастомизации конфигурации Nginx отредактируйте `infra/nginx.conf`.

### SSL/TLS (HTTPS)

Для production рекомендуется настроить HTTPS. Добавьте в `docker-compose.prod.yml` сервис для Let's Encrypt (certbot) или настройте SSL вручную.

## Troubleshooting

### Контейнеры не запускаются

Проверьте логи:
```bash
docker-compose -f docker-compose.prod.yml logs
```

### База данных недоступна

Убедитесь, что PostgreSQL запущен и здоров:
```bash
docker-compose -f docker-compose.prod.yml exec db pg_isready -U postgres
```

### Celery worker не обрабатывает задачи

Проверьте подключение к RabbitMQ:
```bash
docker-compose -f docker-compose.prod.yml logs celery_worker
docker-compose -f docker-compose.prod.yml logs rabbitmq
```

### Media файлы не отображаются

Проверьте права доступа к volume и конфигурацию Nginx:
```bash
docker-compose -f docker-compose.prod.yml exec nginx ls -la /usr/share/nginx/html/media/
```

## Безопасность

### Рекомендации для production

1. **Измените все пароли по умолчанию** в `.env` файле
2. **Используйте сильные пароли** (минимум 16 символов)
3. **Не коммитьте `.env` файл** в репозиторий
4. **Настройте firewall** для ограничения доступа к портам
5. **Используйте HTTPS** для внешнего доступа
6. **Регулярно обновляйте** Docker образы
7. **Настройте мониторинг** и алертинг
8. **Делайте регулярные backup**
9. **Ограничьте доступ к PgAdmin и RabbitMQ Management** через firewall
10. **Используйте secrets management** (Docker Swarm secrets, Kubernetes secrets)

## Структура volumes

```
infra_postgres_data     - данные PostgreSQL
infra_pgadmin_data      - конфигурация PgAdmin
infra_redis_data        - данные Redis
infra_rabbitmq_data     - данные RabbitMQ
infra_media_data        - загруженные media файлы
infra_logs_data         - логи приложения
```

## Поддержка

При возникновении проблем:
1. Проверьте логи всех сервисов
2. Убедитесь, что все переменные окружения настроены корректно
3. Проверьте доступность сервисов через health checks
4. Обратитесь к документации Docker Compose

## Лицензия

Cafe Reservation System © 2024
