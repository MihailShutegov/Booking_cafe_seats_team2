#!/usr/bin/env python3
"""Скрипт для запуска Flower - веб-интерфейса для мониторинга Celery."""

import signal
import subprocess
import sys


def signal_handler(signum, frame) -> None:
    """Обработчик сигналов для корректного завершения."""
    print(f"\nПолучен сигнал {signum}, завершаем Flower...")
    sys.exit(0)


def main() -> None:
    """Основная функция запуска Flower."""
    # Регистрируем обработчики сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    # Запускаем Flower через стандартную команду Celery
    cmd = [
        sys.executable, '-m', 'celery',
        '-A', 'app.core.celery_app',
        'flower',
        '--port=5555',
        '--address=0.0.0.0',
    ]

    try:
        # Запускаем команду в директории src
        subprocess.run(cmd, cwd='.')
    except KeyboardInterrupt:
        print("\nПолучен KeyboardInterrupt, завершаем Flower...")
        sys.exit(0)
    except Exception as e:
        print(f"Ошибка при запуске Flower: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
