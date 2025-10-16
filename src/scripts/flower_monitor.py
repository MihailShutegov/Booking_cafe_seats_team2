#!/usr/bin/env python3
"""
Скрипт для запуска Flower - веб-интерфейса для мониторинга Celery.
"""

import subprocess
import sys

if __name__ == '__main__':
    # Запускаем Flower через стандартную команду Celery
    # Без костылей с sys.path - используем относительный путь к модулю
    cmd = [
        sys.executable, '-m', 'celery',
        '-A', 'app.core.celery_app',
        'flower',
        '--port=5555',
        '--address=0.0.0.0'
    ]

    # Запускаем команду в директории src
    subprocess.run(cmd, cwd='.')
