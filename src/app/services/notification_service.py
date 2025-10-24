from typing import Any, Dict

from sqlalchemy.ext.asyncio import AsyncSession

from app.logging import get_logger
from app.models.booking import Booking
from app.models.user import User
from app.tasks.notifications import (
    send_admin_notification,
    send_manager_notification,
)
from app.tasks.reminders import (
    cancel_booking_reminders,
    schedule_booking_reminders,
    send_no_show_reminder,
)

logger = get_logger(__name__)


class NotificationService:
    """Сервис для управления уведомлениями и напоминаниями о бронированиях."""

    @staticmethod
    async def send_booking_created_notifications(
        booking: Booking,
        session: AsyncSession,
    ) -> Dict[str, Any]:
        """Отправка уведомлений при создании нового бронирования.

        Args:
            booking: Созданное бронирование
            session: Сессия базы данных

        """
        try:
            logger.info(
                f'Отправка уведомлений о создании бронирования {booking.id}',
            )

            # Получаем менеджеров кафе
            manager_ids = [manager.id for manager in booking.cafe.managers]

            # Отправляем уведомление менеджерам кафе
            if manager_ids:
                manager_task = send_manager_notification.delay(
                    cafe_id=booking.cafe_id,
                    booking_data={
                        'id': booking.id,
                        'user_id': booking.user_id,
                        'guest_number': booking.guest_number,
                        'booking_date': booking.booking_date.isoformat(),
                        'note': booking.note,
                        'cafe_name': booking.cafe.name,
                    },
                    notification_type='created',
                )
                logger.info(
                    f'Задача уведомления менеджерам запланирована: '
                    f'{manager_task.id}',
                    )

            # Отправляем уведомление администраторам
            admin_task = send_admin_notification.delay(
                booking_id=booking.id,
                notification_type='created',
                additional_data={
                    'cafe_id': booking.cafe_id,
                    'user_id': booking.user_id,
                    'guest_number': booking.guest_number,
                },
            )
            logger.info(
                f'Задача уведомления администраторам запланирована: '
                f'{admin_task.id}',
                )

            # Планируем напоминания для пользователя
            if booking.time_slots:
                # Берем первое время слота для планирования напоминаний
                first_slot = min(
                    booking.time_slots,
                    key=lambda x: x.start_time,
                    )
                reminder_task = schedule_booking_reminders.delay(
                    booking_id=booking.id,
                    user_id=booking.user_id,
                    booking_date=booking.booking_date.isoformat(),
                    booking_time=first_slot.start_time.isoformat(),
                )
                logger.info(
                    f'Задача планирования напоминаний запланирована: '
                    f'{reminder_task.id}',
                    )

            return {
                'success': True,
                'message': 'All notifications scheduled successfully',
                'tasks': {
                    'manager_notification': (
                        manager_task.id if manager_ids else None
                        ),
                    'admin_notification': admin_task.id,
                    'reminder_scheduling': (
                        reminder_task.id if booking.time_slots else None
                        ),
                },
            }

        except Exception as e:
            logger.error(
                f'Ошибка отправки уведомлений о создании '
                f'бронирования: {str(e)}',
                )
            return {
                'success': False,
                'message': f'Error scheduling notifications: {str(e)}',
            }

    @staticmethod
    async def send_booking_updated_notifications(
        booking: Booking,
        session: AsyncSession,
        changes: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Отправка уведомлений при обновлении бронирования.

        Args:
            booking: Обновленное бронирование
            session: Сессия базы данных
            changes: Информация об изменениях

        """
        try:
            logger.info(
                f'Отправка уведомлений об обновлении бронирования {booking.id}',
            )

            # Получаем менеджеров кафе
            manager_ids = [manager.id for manager in booking.cafe.managers]

            # Отправляем уведомление менеджерам кафе
            if manager_ids:
                manager_task = send_manager_notification.delay(
                    cafe_id=booking.cafe_id,
                    booking_data={
                        'id': booking.id,
                        'user_id': booking.user_id,
                        'guest_number': booking.guest_number,
                        'booking_date': booking.booking_date.isoformat(),
                        'note': booking.note,
                        'cafe_name': booking.cafe.name,
                        'changes': changes or {},
                    },
                    notification_type='updated',
                )
                logger.info(
                    f'Задача уведомления менеджерам запланирована: '
                    f'{manager_task.id}',
                    )

            # Отправляем уведомление администраторам
            admin_task = send_admin_notification.delay(
                booking_id=booking.id,
                notification_type='updated',
                additional_data={
                    'cafe_id': booking.cafe_id,
                    'user_id': booking.user_id,
                    'changes': changes or {},
                },
            )
            logger.info(
                f'Задача уведомления администраторам запланирована: '
                f'{admin_task.id}',
                )

            # Если изменились дата или время, перепланируем напоминания
            if changes and (
                'booking_date' in changes or 'time_slots' in changes
            ):
                # Отменяем старые напоминания
                cancel_task = cancel_booking_reminders.delay(
                    booking_id=booking.id,
                    user_id=booking.user_id,
                )
                logger.info(
                    f'Задача отмены напоминаний запланирована: '
                    f'{cancel_task.id}',
                    )

                # Планируем новые напоминания
                if booking.time_slots:
                    first_slot = min(
                        booking.time_slots,
                        key=lambda x: x.start_time,
                        )
                    reminder_task = schedule_booking_reminders.delay(
                        booking_id=booking.id,
                        user_id=booking.user_id,
                        booking_date=booking.booking_date.isoformat(),
                        booking_time=first_slot.start_time.isoformat(),
                    )
                    logger.info(
                        f'Задача планирования новых напоминаний '
                        f'запланирована: {reminder_task.id}',
                        )

            return {
                'success': True,
                'message': 'All update notifications scheduled successfully',
                'tasks': {
                    'manager_notification': (
                        manager_task.id if manager_ids else None
                        ),
                    'admin_notification': admin_task.id,
                    'cancel_reminders': (
                        cancel_task.id if changes
                        and (
                            'booking_date' in changes
                            or 'time_slots' in changes
                            ) else None
                    ),
                    'new_reminders': (
                        reminder_task.id if changes
                        and (
                            'booking_date' in changes
                            or 'time_slots' in changes
                            ) and booking.time_slots else None
                    ),
                },
            }

        except Exception as e:
            logger.error(
                f'Ошибка отправки уведомлений об '
                f'обновлении бронирования: {str(e)}',
            )
            return {
                'success': False,
                'message': f'Error scheduling update notifications: {str(e)}',
            }

    @staticmethod
    async def send_booking_cancelled_notifications(
        booking: Booking,
        session: AsyncSession,
        cancelled_by: User,
    ) -> Dict[str, Any]:
        """Отправка уведомлений при отмене бронирования.

        Args:
            booking: Отмененное бронирование
            session: Сессия базы данных
            cancelled_by: Пользователь, который отменил бронирование

        """
        try:
            logger.info(
                f'Отправка уведомлений об отмене бронирования {booking.id}',
            )

            # Получаем менеджеров кафе
            manager_ids = [manager.id for manager in booking.cafe.managers]

            # Отправляем уведомление менеджерам кафе
            if manager_ids:
                manager_task = send_manager_notification.delay(
                    cafe_id=booking.cafe_id,
                    booking_data={
                        'id': booking.id,
                        'user_id': booking.user_id,
                        'guest_number': booking.guest_number,
                        'booking_date': booking.booking_date.isoformat(),
                        'note': booking.note,
                        'cafe_name': booking.cafe.name,
                        'cancelled_by': {
                            'id': cancelled_by.id,
                            'username': cancelled_by.username,
                            'role': (
                                cancelled_by.role.name
                                if hasattr(cancelled_by.role, 'name')
                                else str(cancelled_by.role)
                            ),
                        },
                    },
                    notification_type='cancelled',
                )
                logger.info(
                    f'Задача уведомления менеджерам запланирована: '
                    f'{manager_task.id}',
                    )

            # Отправляем уведомление администраторам
            admin_task = send_admin_notification.delay(
                booking_id=booking.id,
                notification_type='cancelled',
                additional_data={
                    'cafe_id': booking.cafe_id,
                    'user_id': booking.user_id,
                    'cancelled_by': {
                        'id': cancelled_by.id,
                        'username': cancelled_by.username,
                        'role': (
                            cancelled_by.role.name
                            if hasattr(cancelled_by.role, 'name')
                            else str(cancelled_by.role)
                        ),
                    },
                },
            )
            logger.info(
                f'Задача уведомления администраторам запланирована: '
                f'{admin_task.id}',
                )

            # Отменяем все запланированные напоминания
            cancel_task = cancel_booking_reminders.delay(
                booking_id=booking.id,
                user_id=booking.user_id,
            )
            logger.info(
                f'Задача отмены напоминаний запланирована: {cancel_task.id}',
                )

            return {
                'success': True,
                'message': (
                    'All cancellation notifications scheduled successfully'
                    ),
                'tasks': {
                    'manager_notification': (
                        manager_task.id if manager_ids else None
                        ),
                    'admin_notification': admin_task.id,
                    'cancel_reminders': cancel_task.id,
                },
            }

        except Exception as e:
            logger.error(
                f'Ошибка отправки уведомлений об отмене бронирования: {str(e)}',
                )
            return {
                'success': False,
                'message': (
                    f'Error scheduling cancellation notifications: {str(e)}'
                ),
            }

    @staticmethod
    async def send_no_show_notification(
        booking: Booking,
        session: AsyncSession,
    ) -> Dict[str, Any]:
        """Отправка уведомления о неявке на бронирование.

        Args:
            booking: Бронирование, на которое не явились
            session: Сессия базы данных

        """
        try:
            logger.info(
                f'Отправка уведомления о неявке для бронирования {booking.id}',
                )

            # Отправляем напоминание пользователю о неявке
            no_show_task = send_no_show_reminder.delay(
                booking_id=booking.id,
                user_id=booking.user_id,
            )
            logger.info(
                f'Задача напоминания о неявке запланирована: {no_show_task.id}',
                )

            # Уведомляем менеджеров кафе
            manager_ids = [manager.id for manager in booking.cafe.managers]
            if manager_ids:
                manager_task = send_manager_notification.delay(
                    cafe_id=booking.cafe_id,
                    booking_data={
                        'id': booking.id,
                        'user_id': booking.user_id,
                        'guest_number': booking.guest_number,
                        'booking_date': booking.booking_date.isoformat(),
                        'cafe_name': booking.cafe.name,
                    },
                    notification_type='no_show',
                )
                logger.info(
                    f'Задача уведомления менеджерам о неявке запланирована: '
                    f'{manager_task.id}',
                    )

            return {
                'success': True,
                'message': 'No-show notifications scheduled successfully',
                'tasks': {
                    'no_show_reminder': no_show_task.id,
                    'manager_notification': (
                        manager_task.id if manager_ids else None
                        ),
                },
            }

        except Exception as e:
            logger.error(f'Ошибка отправки уведомления о неявке: {str(e)}')
            return {
                'success': False,
                'message': f'Error scheduling no-show notification: {str(e)}',
            }


notification_service = NotificationService()
