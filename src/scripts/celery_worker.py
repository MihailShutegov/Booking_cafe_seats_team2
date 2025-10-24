#!/usr/bin/env python3
"""Скрипт для запуска Celery worker.
Используется для обработки задач уведомлений и напоминаний.
"""

import signal
import subprocess
import sys


def signal_handler(signum, frame) -> None:
    """Обработчик сигналов для корректного завершения."""
    print(f"\nПолучен сигнал {signum}, завершаем worker...")
    sys.exit(0)


def main() -> None:
    """Основная функция запуска worker."""
    # Регистрируем обработчики сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    # Запускаем Celery worker через стандартную команду
    cmd = [
        sys.executable, '-m', 'celery',
        '-A', 'app.core.celery_app',
        'worker',
        '--loglevel=info',
        '--concurrency=4',
        '--queues=notifications,reminders',
        '--hostname=worker@%h',
    ]

    try:
        # Запускаем команду в директории src
        subprocess.run(cmd, cwd='.')
    except KeyboardInterrupt:
        print("\nПолучен KeyboardInterrupt, завершаем worker...")
        sys.exit(0)
    except Exception as e:
        print(f"Ошибка при запуске worker: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
