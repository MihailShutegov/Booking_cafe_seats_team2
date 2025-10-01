#!/usr/bin/env python3
"""
Быстрый тест API для проверки работоспособности системы.
"""

import requests
import sys

BASE_URL = "http://localhost:8000"


def test_server_availability():
    """Проверка доступности сервера"""
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print("✅ Сервер доступен")
            return True
        else:
            print(f"❌ Сервер недоступен (статус: {response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка подключения: {e}")
        return False


def test_login():
    """Тест логина"""
    login_data = {
        "username": "admin@example.com",
        "password": "admin123"
    }

    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10
        )

        if response.status_code == 200:
            token = response.json().get("access_token")
            print("✅ Логин успешен")
            return token
        else:
            print(f"❌ Ошибка логина: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка запроса: {e}")
        return None


def test_protected_endpoint(token):
    """Тест защищенного эндпоинта"""
    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.get(
            f"{BASE_URL}/users/me", headers=headers, timeout=10
        )

        if response.status_code == 200:
            user_data = response.json()
            username = user_data.get('username')
            print(f"✅ Защищенный эндпоинт работает. Пользователь: {username}")
            return True
        else:
            print(
                f"❌ Ошибка защищенного эндпоинта: "
                f"{response.status_code} - {response.text}"
            )
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка запроса: {e}")
        return False


def test_logging():
    """Проверка системы логирования"""
    try:
        with open("logs/app.log", "r") as f:
            lines = f.readlines()
            if lines:
                print(f"✅ Логи найдены ({len(lines)} строк)")
                # Показать последние 3 строки
                print("Последние записи в логах:")
                for line in lines[-3:]:
                    print(f"  {line.strip()}")
                return True
            else:
                print("❌ Логи пусты")
                return False
    except FileNotFoundError:
        print("❌ Файл логов не найден")
        return False
    except Exception as e:
        print(f"❌ Ошибка чтения логов: {e}")
        return False


def main():
    """Основная функция тестирования"""
    print("🚀 Запуск быстрого теста API...")
    print("=" * 50)

    # Тест 1: Доступность сервера
    print("1. Проверка доступности сервера...")
    if not test_server_availability():
        print("❌ Сервер недоступен. Убедитесь, что приложение запущено.")
        sys.exit(1)

    # Тест 2: Логин
    print("\n2. Тестирование логина...")
    token = test_login()
    if not token:
        print("❌ Не удалось получить токен. Проверьте настройки пользователя.")
        sys.exit(1)

    # Тест 3: Защищенный эндпоинт
    print("\n3. Тестирование защищенного эндпоинта...")
    if not test_protected_endpoint(token):
        print("❌ Защищенные эндпоинты не работают.")
        sys.exit(1)

    # Тест 4: Логирование
    print("\n4. Проверка системы логирования...")
    test_logging()

    print("\n" + "=" * 50)
    print("✅ Все основные тесты пройдены успешно!")
    print("📝 Для детального тестирования используйте TESTING.md")
    print("🔧 Для настройки переменных окружения используйте ENV_SETUP.md")


if __name__ == "__main__":
    main()