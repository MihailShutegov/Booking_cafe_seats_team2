#!/usr/bin/env python3
"""
Скрипт для запуска Celery worker.
Используется для обработки задач уведомлений и напоминаний.
"""

import subprocess
import sys

if __name__ == '__main__':
    # Запускаем Celery worker через стандартную команду
    # Без костылей с sys.path - используем относительный путь к модулю
    cmd = [
        sys.executable, '-m', 'celery',
        '-A', 'app.core.celery_app',
        'worker',
        '--loglevel=info',
        '--concurrency=4',
        '--queues=notifications,reminders',
        '--hostname=worker@%h'
    ]

    # Запускаем команду в директории src
    subprocess.run(cmd, cwd='.')
