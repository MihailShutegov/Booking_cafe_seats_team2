from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from app.core.celery_app import celery_app
from app.logging import get_logger

logger = get_logger(__name__)


@celery_app.task(
    bind=True, name='app.tasks.reminders.send_booking_reminder',
)
def send_booking_reminder(
    self,
    booking_id: int,
    user_id: int,
    reminder_type: str = 'upcoming',
) -> Dict[str, Any]:
    """Отправка напоминания пользователю о предстоящем бронировании.

    Args:
        booking_id: ID бронирования
        user_id: ID пользователя
        reminder_type: Тип напоминания 'upcoming', 'day_before', 'hour_before'

    """
    try:
        logger.info(
            f'Запуск напоминания о бронировании {booking_id}, '
            f'пользователь {user_id}, тип: {reminder_type}',
        )

        # Здесь должна быть логика отправки напоминания пользователю
        # В реальном проекте это может быть email, SMS, push-уведомления

        # Симуляция отправки напоминания
        reminder_data = {
            'booking_id': booking_id,
            'user_id': user_id,
            'reminder_type': reminder_type,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'status': 'sent',
        }

        logger.info(
            f'Напоминание о бронировании {booking_id} '
            f'успешно отправлено пользователю {user_id}',
        )

        return {
            'success': True,
            'message': (
                f'Reminder {reminder_type} sent for booking {booking_id}'
                ),
            'data': reminder_data,
        }

    except Exception as exc:
        logger.error(
            f'Ошибка отправки напоминания о бронировании {booking_id}: '
            f'{str(exc)}',
        )
        # Повторная попытка через 10 минут
        raise self.retry(exc=exc, countdown=600, max_retries=2)


@celery_app.task(
    bind=True, name='app.tasks.reminders.schedule_booking_reminders',
)
def schedule_booking_reminders(
    self,
    booking_id: int,
    user_id: int,
    booking_date: str,
    booking_time: str,
) -> Dict[str, Any]:
    """Планирование всех напоминаний для бронирования.

    Args:
        booking_id: ID бронирования
        user_id: ID пользователя
        booking_date: Дата бронирования (ISO format)
        booking_time: Время бронирования (ISO format)

    """
    try:
        logger.info(
            f'Запуск планирования напоминаний для бронирования {booking_id}, '
            f'пользователь {user_id}',
        )

        # Парсинг даты и времени
        booking_datetime = datetime.fromisoformat(
            f'{booking_date}T{booking_time}',
        )
        # Убеждаемся, что booking_datetime имеет timezone
        if booking_datetime.tzinfo is None:
            booking_datetime = booking_datetime.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)

        scheduled_reminders = []

        # Напоминание за день до бронирования
        day_before = booking_datetime - timedelta(days=1)
        if day_before > now:
            day_before_task = send_booking_reminder.apply_async(
                args=[booking_id, user_id, 'day_before'],
                eta=day_before,
            )
            scheduled_reminders.append({
                'type': 'day_before',
                'scheduled_for': day_before.isoformat(),
                'task_id': day_before_task.id,
            })

        # Напоминание за час до бронирования
        hour_before = booking_datetime - timedelta(hours=1)
        if hour_before > now:
            hour_before_task = send_booking_reminder.apply_async(
                args=[booking_id, user_id, 'hour_before'],
                eta=hour_before,
            )
            scheduled_reminders.append({
                'type': 'hour_before',
                'scheduled_for': hour_before.isoformat(),
                'task_id': hour_before_task.id,
            })

        # Напоминание за 15 минут до бронирования
        minutes_before = booking_datetime - timedelta(minutes=15)
        if minutes_before > now:
            minutes_before_task = send_booking_reminder.apply_async(
                args=[booking_id, user_id, 'upcoming'],
                eta=minutes_before,
            )
            scheduled_reminders.append({
                'type': 'upcoming',
                'scheduled_for': minutes_before.isoformat(),
                'task_id': minutes_before_task.id,
            })

        logger.info(
            f'Планирование напоминаний для бронирования '
            f'{booking_id} завершено. '
            f'Запланировано {len(scheduled_reminders)} напоминаний',
        )

        return {
            'success': True,
            'message': f'Scheduled {len(scheduled_reminders)} reminders '
                       f'for booking {booking_id}',
            'data': {
                'booking_id': booking_id,
                'user_id': user_id,
                'scheduled_reminders': scheduled_reminders,
                'timestamp': datetime.now(timezone.utc).isoformat(),
            },
        }

    except Exception as exc:
        logger.error(
            f'Ошибка планирования напоминаний для бронирования {booking_id}: '
            f'{str(exc)}',
        )
        raise self.retry(exc=exc, countdown=300, max_retries=3)


@celery_app.task(
    bind=True, name='app.tasks.reminders.cancel_booking_reminders',
)
def cancel_booking_reminders(
    self,
    booking_id: int,
    user_id: int,
) -> Dict[str, Any]:
    """Отмена всех запланированных напоминаний для бронирования.

    Args:
        booking_id: ID бронирования
        user_id: ID пользователя

    """
    try:
        logger.info(
            f'Запуск отмены напоминаний для бронирования {booking_id}, '
            f'пользователь {user_id}',
        )

        # Здесь должна быть логика отмены запланированных задач
        # В реальном проекте нужно хранить task_id для возможности отмены

        # Симуляция отмены напоминаний
        cancellation_data = {
            'booking_id': booking_id,
            'user_id': user_id,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'status': 'cancelled',
        }

        logger.info(
            f'Отмена напоминаний для бронирования {booking_id} завершена, '
            f'пользователь {user_id}',
        )

        return {
            'success': True,
            'message': f'Reminders cancelled for booking {booking_id}',
            'data': cancellation_data,
        }

    except Exception as exc:
        logger.error(
            f'Ошибка отмены напоминаний для бронирования {booking_id}: '
            f'{str(exc)}',
        )
        raise self.retry(exc=exc, countdown=300, max_retries=3)


@celery_app.task(
    bind=True, name='app.tasks.reminders.send_no_show_reminder',
)
def send_no_show_reminder(
    self,
    booking_id: int,
    user_id: int,
) -> Dict[str, Any]:
    """Отправка напоминания о том, что пользователь не явился на бронирование.

    Args:
        booking_id: ID бронирования
        user_id: ID пользователя

    """
    try:
        logger.info(
            f'Запуск напоминания о неявке для бронирования {booking_id}, '
            f'пользователь {user_id}',
        )

        # Здесь должна быть логика отправки напоминания о неявке
        # и возможных последствиях (например, блокировка на некоторое время)

        reminder_data = {
            'booking_id': booking_id,
            'user_id': user_id,
            'reminder_type': 'no_show',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'status': 'sent',
        }

        logger.info(
            f'Напоминание о неявке для бронирования {booking_id} '
            f'успешно отправлено пользователю {user_id}',
        )

        return {
            'success': True,
            'message': f'No-show reminder sent for booking {booking_id}',
            'data': reminder_data,
        }

    except Exception as exc:
        logger.error(
            f'Ошибка отправки напоминания о неявке '
            f'для бронирования {booking_id}: '
            f'{str(exc)}',
        )
        raise self.retry(exc=exc, countdown=600, max_retries=2)
