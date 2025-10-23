# 🚀 Быстрый старт для production

## Для разработчика (загрузка образа)

```bash
# 1. Войдите в Docker Hub
docker login

# 2. Соберите и загрузите образ
docker build -f infra/Dockerfile.prod -t alexeyfilichkin/cafe-reservation:latest .
docker push alexeyfilichkin/cafe-reservation:latest
```

## Для деплоя на сервер

### Шаг 1: Скопируйте файлы на сервер

```bash
# Минимально необходимые файлы:
scp infra/docker-compose.prod.hub.yml user@server:/app/infra/
scp infra/nginx.conf user@server:/app/infra/
scp infra/.env user@server:/app/infra/
```

### Шаг 2: Настройте .env

На сервере отредактируйте `/app/infra/.env`:

```env
# Docker Image (ОБЯЗАТЕЛЬНО!)
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest

# Безопасные пароли для production
SECRET=your-strong-secret-key
POSTGRES_PASSWORD=strong-postgres-password
PGADMIN_DEFAULT_PASSWORD=strong-pgadmin-password
REDIS_PASSWORD=strong-redis-password
RABBITMQ_PASSWORD=strong-rabbitmq-password
FLOWER_PASSWORD=strong-flower-password

# Остальные настройки
POSTGRES_DB=cafe_reservation_system
FIRST_SUPERUSER_EMAIL=admin@yourdomain.com
FIRST_SUPERUSER_PASSWORD=strong-admin-password
```

### Шаг 3: Запустите приложение

```bash
cd /app/infra
docker-compose -f docker-compose.prod.hub.yml up -d
```

### Шаг 4: Проверьте статус

```bash
docker-compose -f docker-compose.prod.hub.yml ps
docker-compose -f docker-compose.prod.hub.yml logs -f
```

## Доступ к сервисам

- **API**: http://server-ip/api/
- **Docs**: http://server-ip/docs
- **PgAdmin**: http://server-ip:5050
- **Flower**: http://server-ip:5555
- **RabbitMQ**: http://server-ip:15672

## Обновление приложения

```bash
cd /app/infra

# 1. Скачайте новый образ
docker-compose -f docker-compose.prod.hub.yml pull

# 2. Перезапустите контейнеры
docker-compose -f docker-compose.prod.hub.yml up -d

# 3. Проверьте логи
docker-compose -f docker-compose.prod.hub.yml logs -f backend
```

## Полезные команды

```bash
# Остановить все
docker-compose -f docker-compose.prod.hub.yml down

# Посмотреть логи конкретного сервиса
docker-compose -f docker-compose.prod.hub.yml logs -f backend
docker-compose -f docker-compose.prod.hub.yml logs -f celery_worker
docker-compose -f docker-compose.prod.hub.yml logs -f flower
docker-compose -f docker-compose.prod.hub.yml logs -f nginx
docker-compose -f docker-compose.prod.hub.yml logs -f db
docker-compose -f docker-compose.prod.hub.yml logs -f rabbitmq
docker-compose -f docker-compose.prod.hub.yml logs -f redis

# Перезапустить конкретный сервис
docker-compose -f docker-compose.prod.hub.yml restart backend

# Backup БД
docker-compose -f docker-compose.prod.hub.yml exec db pg_dump -U postgres cafe_reservation_system > backup.sql

# Зайти в контейнер
docker-compose -f docker-compose.prod.hub.yml exec backend bash
```

## Переключение версий

В `.env` измените версию образа:

```env
# Стабильная версия
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:v1.0.0

# Последняя версия
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest
```

Затем обновите:
```bash
docker-compose -f docker-compose.prod.hub.yml pull
docker-compose -f docker-compose.prod.hub.yml up -d
```

## Troubleshooting

### Контейнеры не запускаются
```bash
docker-compose -f docker-compose.prod.hub.yml logs
```

### Ошибка "image not found"
Проверьте:
1. Правильно ли указан `DOCKER_IMAGE` в `.env`?
2. Существует ли образ на Docker Hub?
3. Нужна ли авторизация? `docker login`

### База данных недоступна
```bash
docker-compose -f docker-compose.prod.hub.yml exec db pg_isready -U postgres
```
