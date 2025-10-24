from celery import Celery

from app.core.config import settings

# Создание экземпляра Celery
celery_app = Celery(
    'cafe_reservation',
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=['app.tasks.notifications', 'app.tasks.reminders'],
)

# Конфигурация Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 минут
    task_soft_time_limit=25 * 60,  # 25 минут
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    # Настройки очередей с приоритетами
    task_routes={
        'app.tasks.notifications.*': {'queue': 'notifications', 'priority': 9},
        'app.tasks.reminders.*': {'queue': 'reminders', 'priority': 5},
    },
    # Настройки для RabbitMQ
    broker_connection_retry_on_startup=True,
    broker_connection_retry=True,
    broker_connection_max_retries=10,
)

# Автоматическое обнаружение задач
celery_app.autodiscover_tasks(['app.tasks'])
