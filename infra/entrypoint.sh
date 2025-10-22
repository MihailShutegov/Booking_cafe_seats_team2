#!/bin/bash
set -e

echo "=== Starting Cafe Reservation System ==="

# Переход в рабочую директорию
cd /app/src

# Определяем режим работы из аргументов командной строки
MODE="${1:-backend}"

# Функция ожидания PostgreSQL
wait_for_postgres() {
  echo "Waiting for PostgreSQL to be ready..."
  until PGPASSWORD=$POSTGRES_PASSWORD psql -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c '\q' 2>/dev/null; do
    echo "PostgreSQL is unavailable - sleeping"
    sleep 2
  done
  echo "PostgreSQL is up and running!"
}

# Функция ожидания Redis
wait_for_redis() {
  echo "Waiting for Redis to be ready..."
  until python -c "import redis; r = redis.Redis(host='$REDIS_HOST', port=$REDIS_PORT, password='${REDIS_PASSWORD:-}', socket_connect_timeout=2); r.ping()" 2>/dev/null; do
    echo "Redis is unavailable - sleeping"
    sleep 2
  done
  echo "Redis is up and running!"
}

# Функция ожидания RabbitMQ
wait_for_rabbitmq() {
  echo "Waiting for RabbitMQ to be ready..."
  until python -c "import pika; conn = pika.BlockingConnection(pika.ConnectionParameters(host='$RABBITMQ_HOST', port=$RABBITMQ_PORT, credentials=pika.PlainCredentials('${RABBITMQ_USER:-admin}', '${RABBITMQ_PASSWORD:-admin123}'))); conn.close()" 2>/dev/null; do
    echo "RabbitMQ is unavailable - sleeping"
    sleep 2
  done
  echo "RabbitMQ is up and running!"
}

# Создание директорий для медиа и логов с правильными правами
mkdir -p /app/src/media /app/src/logs
chmod -R 755 /app/src/media
chmod -R 755 /app/src/logs

case "$MODE" in
  backend)
    echo "=== Starting Backend Mode ==="
    wait_for_postgres
    wait_for_redis
    wait_for_rabbitmq

    # Выполнение миграций Alembic
    echo "Running database migrations..."
    alembic upgrade head
    echo "Migrations completed successfully!"

    # Запуск FastAPI приложения
    echo "Starting FastAPI application..."
    # Используем 1 worker чтобы избежать race condition при создании первого пользователя
    # После первого запуска можно увеличить до 4
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --log-level info
    ;;

  celery_worker)
    echo "=== Starting Celery Worker Mode ==="
    wait_for_postgres
    wait_for_redis
    wait_for_rabbitmq

    # Запуск Celery Worker
    echo "Starting Celery Worker..."
    exec python scripts/celery_worker.py
    ;;

  flower)
    echo "=== Starting Flower Mode ==="
    wait_for_rabbitmq

    # Запуск Flower
    echo "Starting Flower monitoring..."
    exec python scripts/flower_monitor.py
    ;;

  *)
    echo "Unknown mode: $MODE"
    echo "Available modes: backend, celery_worker, flower"
    exit 1
    ;;
esac
