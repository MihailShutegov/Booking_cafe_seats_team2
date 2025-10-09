# Тесты для модуля User

Комплексные тесты для функциональности пользователей в системе бронирования кафе.

## Структура тестов

- `conftest.py` - фикстуры и конфигурация тестов
- `test_validators.py` - тесты валидаторов схем и полей
- `test_auth.py` - тесты регистрации и авторизации
- `test_user_crud.py` - тесты CRUD операций
- `test_user_endpoints.py` - тесты эндпоинтов API
- `test_api_validators.py` - тесты валидаторов API уровня

## Подготовка к запуску

### 1. Создание тестовой базы данных

```bash
# Войдите в PostgreSQL
psql -U postgres

# Создайте тестовую базу данных
# Имя должно соответствовать POSTGRES_DB из .env + суффикс _test
# Например, если POSTGRES_DB=cafe_eservation_system
CREATE DATABASE cafe_eservation_system_test;

# Дайте права вашему пользователю
GRANT ALL PRIVILEGES ON DATABASE cafe_eservation_system_test TO your_user;

# Или через одну команду:
# createdb -U postgres cafe_eservation_system_test
```

### 2. Установка зависимостей

```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Установите основные зависимости (если еще не установлены)
pip install -r src/requirements.txt

# Установите дополнительные зависимости для тестов
pip install pytest-asyncio httpx
```

### 3. Настройка переменных окружения

Тесты автоматически загружают настройки из `infra/.env` и используют тестовую БД.

**Важно**: В `pytest.ini` указан `pythonpath = src`, поэтому в тестах используются импорты вида `from app.*` (без префикса `src.`).

**Важно:** Тесты автоматически используют БД с суффиксом `_test`, например:
- Если в `.env` указано `POSTGRES_DB=booking_cafe`
- Тесты будут использовать `booking_cafe_test`

Убедитесь, что в файле `infra/.env` настроены параметры подключения к БД:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=booking_cafe
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_password
SECRET=your_secret_key
```

Если файл `.env` не найден, будут использованы значения по умолчанию для тестирования.

## Запуск тестов

### Запустить все тесты

```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
pytest tests/ -v
```

### Запустить конкретный файл с тестами

```bash
# Тесты валидаторов
pytest tests/test_validators.py -v

# Тесты авторизации
pytest tests/test_auth.py -v

# Тесты CRUD
pytest tests/test_user_crud.py -v

# Тесты эндпоинтов
pytest tests/test_user_endpoints.py -v

# Тесты API валидаторов
pytest tests/test_api_validators.py -v
```

### Запустить конкретный тест

```bash
# Запустить один класс тестов
pytest tests/test_auth.py::TestRegistration -v

# Запустить один тест
pytest tests/test_auth.py::TestRegistration::test_register_user_with_email -v
```

### Запустить с покрытием кода

```bash
# Установите pytest-cov если еще не установлен
pip install pytest-cov

# Запустите тесты с отчетом о покрытии
pytest tests/ --cov=app --cov-report=html --cov-report=term

# Откройте отчет
open htmlcov/index.html
```

### Запустить тесты по маркерам

```bash
# Только тесты валидаторов
pytest -m validators -v

# Только тесты авторизации
pytest -m auth -v

# Только CRUD тесты
pytest -m crud -v

# Только тесты эндпоинтов
pytest -m endpoints -v

# Быстрые тесты (без БД)
pytest -m fast -v

# Медленные тесты
pytest -m slow -v
```

## Описание тестов

### test_validators.py
- Валидация телефона (формат +7XXXXXXXXXX)
- Валидация Telegram ID (только цифры, положительное число)
- Валидация пароля (минимум 8 символов, заглавные, строчные, цифры)
- Валидация роли пользователя
- Валидация схем Pydantic (UserCreate, UserUpdate и т.д.)

### test_auth.py
- Регистрация пользователей (с email, phone, обоими)
- Проверка уникальности при регистрации
- Вход по email и phone
- Выход из системы
- Создание пользователей администратором с разными ролями
- Проверка прав доступа при создании

### test_user_crud.py
- Чтение пользователей (по ID, email, username, phone)
- Получение списков пользователей
- Фильтрация активных/неактивных
- Создание пользователей
- Обновление данных пользователей
- Обновление ролей
- Деактивация пользователей (soft delete)

### test_user_endpoints.py
- GET /users/me - получение данных текущего пользователя
- PATCH /users/me - обновление данных текущего пользователя
- GET /users - получение списка пользователей (права доступа)
- POST /users - создание пользователя
- GET /users/{id} - получение пользователя по ID
- PATCH /users/{id} - обновление пользователя по ID
- DELETE /users/{id} - деактивация пользователя
- Проверка прав доступа для разных ролей
- Сложные сценарии (полный жизненный цикл)

### test_api_validators.py
- Валидация уникальности email
- Валидация уникальности username
- Валидация уникальности phone
- Комплексная валидация всех полей
- Проверка исключений при обновлении
- Валидация self-deletion

## Покрытие

Тесты покрывают:
- ✅ Все валидаторы схем
- ✅ Все CRUD операции
- ✅ Все эндпоинты API для пользователей
- ✅ Различные роли (USER, MANAGER, ADMIN)
- ✅ Проверку прав доступа
- ✅ Граничные случаи и ошибки
- ✅ Уникальность полей
- ✅ Активация/деактивация пользователей

## Известные особенности

- Тесты используют отдельную тестовую БД (`booking_cafe_test`)
- База данных пересоздается для каждого теста
- Используются fixtures для создания пользователей с разными ролями
- Токены авторизации генерируются через fixtures
- Предупреждения о невозможности разрешить импорты (httpx, app.*) в IDE - это нормально для тестовой среды

## Troubleshooting

### Ошибка подключения к БД
```
Решение: Проверьте, что PostgreSQL запущен и тестовая БД создана
```

### Ошибки импорта
```
Решение: Убедитесь, что находитесь в корне проекта и PYTHONPATH настроен:
export PYTHONPATH=/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src:$PYTHONPATH
```

### Тесты падают с ошибкой авторизации
```
Решение: Проверьте, что фикстуры создания пользователей работают корректно
```

## Автор

QA Engineer

