# Система бронирования мест в кафе

## Описание проекта

FastAPI приложение для управления бронированием мест в кафе с системой аутентификации пользователей и детальным логированием всех операций.

### Основная функциональность

- **Управление кафе** - создание и редактирование информации о кафе (название, адрес, описание, фото)
- **Управление столами** - добавление столов с указанием количества мест и описанием
- **Временные слоты** - настройка расписания работы кафе и доступных интервалов для бронирования
- **Система бронирования** - бронирование столов на определенное время с указанием количества гостей
- **Меню кафе** - управление блюдами (название, описание, цена, фото)
- **Медиафайлы** - загрузка и обработка изображений для кафе и блюд
- **Пользователи и роли** - регистрация, аутентификация, управление правами доступа
- **Действия и акции** - создание специальных предложений для кафе
- **Логирование** - детальное логирование всех операций в системе

## Структура импортов

Все импорты в проекте используют префикс `app.`:

```python
# Примеры импортов
from app.core.config import settings
from app.models.user import User
from app.schemas.user import UserCreate
from app.crud.user import user_crud
from app.logging import get_logger
```

### Переменные окружения

Файл `.env` находится в папке `infra/.env`. Приложение автоматически находит его при запуске.

## Технологический стек

- **Python 3.12+**
- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с базой данных
- **PostgreSQL** - основная база данных
- **Alembic** - миграции базы данных
- **FastAPI Users** - система аутентификации
- **Loguru** - система логирования
- **Pydantic** - валидация данных
- **Ruff** - линтер и форматтер кода

## Установка и настройка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd 53_54_booking_cafe_seats_team2
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей

```bash
pip install -r src/requirements.txt
```

### 4. Настройка переменных окружения

Создайте файл `infra/.env` со следующими переменными:

```env
# Database settings
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=cafe_booking

# App settings
SECRET=your-secret-key-here-change-in-production
FIRST_SUPERUSER_EMAIL=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin123
FIRST_SUPERUSER_USERNAME=admin
FIRST_SUPERUSER_PHONE=+70000000000
FIRST_SUPERUSER_TG_ID=1
```

### 5. Настройка базы данных

#### Установка PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

**macOS (с Homebrew):**
```bash
brew install postgresql
brew services start postgresql
```

**Windows:**
Скачайте и установите с официального сайта PostgreSQL.

#### Создание базы данных

```bash
# Подключение к PostgreSQL
sudo -u postgres psql

# Создание базы данных и пользователя
CREATE DATABASE cafe_db;
CREATE USER cafe_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE cafe_db TO cafe_user;
\q
```

#### Выполнение миграций

```bash
# Переход в папку src для выполнения миграций
cd src

# Применение существующих миграций
alembic upgrade head

# Проверка текущего состояния
alembic current

# Просмотр истории миграций
alembic history
```

**⚠️ ВАЖНО: Создание новых миграций**
- **Модели обновляются через пулл-реквесты** - изменяйте код, создавайте PR
- **Миграции делает только тимлид** - он пушит миграции в develop
- **НЕ пушите файлы миграций** в репозиторий (они в .gitignore)
- **При получении новых миграций** от тимлида выполните `alembic upgrade head`
- **Подробнее см. [MIGRATIONS.md](docs/MIGRATIONS.md)**

### 6. Запуск приложения

```bash
# Запуск в режиме разработки
python -m uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000

# Запуск в продакшене
python -m uvicorn src.app.main:app --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: http://localhost:8000

## Тестирование API

### 1. Документация API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 2. Основные эндпоинты

Приложение предоставляет следующие группы API:

- **`/auth`** - аутентификация (регистрация, логин, получение токена)
- **`/users`** - управление пользователями
- **`/cafes`** - управление кафе
- **`/tables`** - управление столами в кафе
- **`/timeslots`** - управление временными слотами
- **`/bookings`** - управление бронированиями
- **`/dishes`** - управление меню (блюдами)
- **`/media`** - загрузка и управление медиафайлами
- **`/actions`** - управление акциями и действиями

#### Аутентификация

**Новая логика аутентификации:**
- ✅ **Регистрация**: username + password + (email ИЛИ phone)
- ✅ **Аутентификация**: (email ИЛИ phone) + password

```bash
# Логин по email
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=admin123"

# Логин по номеру телефона
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=+79123456789&password=admin123"

# Получение информации о текущем пользователе
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

#### Управление пользователями

```bash
# Получение списка пользователей
curl -X GET "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Создание пользователя с email
curl -X POST "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "password": "password123",
    "email": "user@example.com"
  }'

# Создание пользователя с номером телефона
curl -X POST "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "phoneuser",
    "password": "password123",
    "phone": "+79123456789"
  }'

# Создание пользователя с email и телефоном
curl -X POST "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "fulluser",
    "password": "password123",
    "email": "user@example.com",
    "phone": "+79123456789",
    "tg_id": "123456789"
  }'

# Обновление пользователя
curl -X PATCH "http://localhost:8000/users/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "updated_username"
  }'

# Деактивация пользователя
curl -X DELETE "http://localhost:8000/users/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 3. Тестовые скрипты

Создайте файл `test_api.py` для автоматического тестирования:

```python
#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://localhost:8000"

def test_login():
    """Тест логина и получения токена"""
    # Логин по email
    login_data = {
        "username": "admin@example.com",
        "password": "admin123"
    }
    
    # Или логин по номеру телефона
    # login_data = {
    #     "username": "+79123456789",
    #     "password": "admin123"
    # }
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        print(f"Токен получен: {token[:50]}...")
        return token
    else:
        print(f"Ошибка логина: {response.text}")
        return None

def test_users_with_token(token):
    """Тест получения списка пользователей"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/users", headers=headers)
    print(f"Статус: {response.status_code}")
    print(f"Ответ: {response.json()}")

if __name__ == "__main__":
    token = test_login()
    if token:
        test_users_with_token(token)
```

## Автоматизированное тестирование

Проект включает комплексный набор автоматизированных тестов с использованием **pytest**.

### Структура тестов

```
tests/
├── conftest.py              # Фикстуры и конфигурация тестов
├── test_validators.py       # Тесты валидаторов схем и полей
├── test_auth.py             # Тесты регистрации и авторизации
├── test_user_crud.py        # Тесты CRUD операций
├── test_user_endpoints.py   # Тесты эндпоинтов API
└── test_api_validators.py   # Тесты валидаторов API уровня
```

### Быстрый старт

#### 1. Установка зависимостей для тестирования

```bash
pip install pytest-asyncio httpx
```

#### 2. Создание тестовой базы данных

```bash
# Подключение к PostgreSQL
psql -U postgres

# Создание тестовой БД (добавляется суффикс _test к основной БД)
CREATE DATABASE cafe_eservation_system_test;
GRANT ALL PRIVILEGES ON DATABASE cafe_eservation_system_test TO your_user;
```

**Важно**: Тесты автоматически добавляют суффикс `_test` к имени БД из `.env`.

#### 3. Запуск тестов

```bash
# Запуск всех тестов
pytest tests/ -v

# Запуск конкретного файла
pytest tests/test_auth.py -v

# Запуск с покрытием кода
pytest tests/ --cov=src/app --cov-report=html

# Запуск тестов по маркерам
pytest tests/ -m unit          # Только unit-тесты
pytest tests/ -m integration   # Только integration-тесты
pytest tests/ -m auth          # Только тесты авторизации
```

### Особенности тестов

- ✅ **134 теста** покрывают все основные функции модуля User
- ✅ Изолированная тестовая БД (автоматически создается и очищается)
- ✅ Тестирование валидаторов, CRUD, эндпоинтов, авторизации
- ✅ Асинхронные тесты с использованием `pytest-asyncio`
- ✅ Фикстуры для автоматической аутентификации
- ✅ Маркеры для категоризации тестов

### Настройки pytest

Конфигурация в файле `pytest.ini`:

```ini
[pytest]
testpaths = tests
pythonpath = src
asyncio_mode = auto
```

**Важно**: В проекте используется `pythonpath = src`, поэтому импорты в тестах используют вид `from app.*` (без префикса `src.`).

### Подробная документация

Полное руководство по тестированию доступно в **[docs/TESTS_README.md](docs/TESTS_README.md)**

## Система логирования

### Настройка логирования

Логирование настроено с использованием библиотеки `loguru` и включает:

- **Консольный вывод** с цветовой подсветкой
- **Файловое логирование** в `logs/app.log`
- **Логирование ошибок** в `logs/errors.log`
- **Ротация логов** по размеру и времени
- **Сжатие старых логов**

### Типы логов

1. **HTTP запросы** - все входящие запросы с информацией о пользователе
2. **Действия пользователей** - создание, обновление, удаление записей
3. **Операции с БД** - все CRUD операции с деталями
4. **Ошибки** - полная трассировка ошибок с контекстом

### Просмотр логов

```bash
# Просмотр всех логов
tail -f logs/app.log

# Просмотр только ошибок
tail -f logs/errors.log

# Поиск по логам
grep "ERROR" logs/app.log
```

## Процесс разработки

### Работа с ветками и пулл-реквестами

#### ❗️ ВАЖНЫЕ ПРАВИЛА:

1. **ВСЕ слияния делаются исключительно через ПУЛЛ РЕКВЕСТЫ**, которые должен посмотреть как минимум тимлид команды.

2. **Ветка main** предназначена для "вылизанного" рабочего кода, который демонстрируется/передается заказчику.

3. **Ветка develop** является основной для работы. Все свои ветки делаем исключительно от ветки develop. Перед созданием новой ветки или перед формированием пулл реквеста обязательно проверяем, что бы в вашей ветке был актуальный код ветки develop (за исключением тех файлов которые вы правили).

4. **В репозиторий должны пушится только те файлы, которые вы правили.** Другие вспомогательные файлы (БД, картинки, видео и т.п.) в коммиты не включаем.

5. **Именование веток:**
   - `feature/<краткое описание функционала>` - ветка для нового функционала
   - `fix/<краткое описание исправления>` - ветка для корректировки/правки уже сделанного (принятого) функционала
   - Рекомендуется в название ветки добавлять номер задачи, над которой работаете

6. **Когда вы сделали пулл реквест, тим-лид команды сделал по нему замечания, вы их исправили и запушили ветку делать новый пулл реквест не требуется. Старый подхватит изменения.**

7. **Перед формированием пулл реквеста на слияние В ОБЯЗАТЕЛЬНОМ порядке проверяем РАБОТОСПОСОБНОСТЬ своего кода.**

### Пошаговый процесс разработки

#### 1. Создание новой ветки

```bash
# Переключение на develop и обновление
git checkout develop
git pull origin develop

# Создание новой ветки
git checkout -b feature/user-authentication
# или
git checkout -b fix/login-validation-error
```

#### 2. Разработка

```bash
# Внесение изменений в код
# ...

# Проверка стилистики кода
ruff check
ruff check --fix

# Тестирование
python -m uvicorn src.app.main:app --reload
# Выполнение тестовых запросов

# Коммит изменений
git add .
git commit -m "feat: add user authentication system"
```

#### 3. Синхронизация с develop

```bash
# Переключение на develop и обновление
git checkout develop
git pull origin develop

# Возврат на свою ветку
git checkout feature/user-authentication

# Слияние изменений из develop
git merge develop
# или
git rebase develop
```

#### 4. Создание пулл-реквеста

```bash
# Пуш ветки в удаленный репозиторий
git push origin feature/user-authentication
```

Затем в интерфейсе GitHub/GitLab создать пулл-реквест:
- **Base branch**: `develop`
- **Compare branch**: `feature/user-authentication`
- **Title**: Краткое описание изменений
- **Description**: Детальное описание того, что было сделано

#### 5. Процесс ревью

1. Тимлид проверяет код
2. При необходимости оставляет комментарии
3. Разработчик исправляет замечания
4. Повторный пуш в ту же ветку автоматически обновляет пулл-реквест
5. После одобрения пулл-реквест мержится в develop

#### 6. Завершение

```bash
# Удаление локальной ветки после мержа
git checkout develop
git pull origin develop
git branch -d feature/user-authentication
```

## Стилистика кода

### Проверка стилистики

```bash
# Проверка стилистики
ruff check

# Автоматическое исправление
ruff check --fix

# Форматирование кода
ruff format
```

### Pre-commit hooks

```bash
# Установка pre-commit hooks
pre-commit install

# Ручной запуск проверок
pre-commit run --all-files
```

## Документация

### Генерация документации

```bash
# Swagger UI
npx redoc-cli serve docs/openapi.yml
# Открыть в браузере: http://localhost:8080

# Swagger Editor
# Перетащи docs/openapi.yml в окно редактора: https://editor.swagger.io
```

## Структура проекта

```
53_54_booking_cafe_seats_team2/
├── src/                          # Исходный код приложения
│   ├── app/                      # Основное приложение
│   │   ├── api/                  # API endpoints
│   │   │   ├── endpoints/        # Конкретные эндпоинты
│   │   │   │   ├── actions.py    # Эндпоинты для действий
│   │   │   │   ├── booking.py    # Эндпоинты бронирования
│   │   │   │   ├── cafes.py      # Эндпоинты кафе
│   │   │   │   ├── dish.py       # Эндпоинты блюд
│   │   │   │   ├── media.py      # Эндпоинты медиафайлов
│   │   │   │   ├── table.py      # Эндпоинты столов
│   │   │   │   ├── timeslot.py   # Эндпоинты временных слотов
│   │   │   │   ├── user.py       # Эндпоинты пользователей
│   │   │   │   └── __init__.py
│   │   │   ├── routers.py        # Роутеры
│   │   │   ├── utils.py          # Утилиты
│   │   │   ├── validators.py     # Валидаторы API
│   │   │   └── __init__.py
│   │   ├── core/                 # Основная логика
│   │   │   ├── base.py           # Базовые классы
│   │   │   ├── config.py         # Конфигурация
│   │   │   ├── constants.py      # Константы
│   │   │   ├── db.py             # Настройки БД
│   │   │   ├── image_processor.py # Обработка изображений
│   │   │   ├── init_db.py        # Инициализация БД
│   │   │   ├── user.py           # Настройки пользователей
│   │   │   └── __init__.py
│   │   ├── crud/                 # CRUD операции
│   │   │   ├── action.py         # CRUD для действий
│   │   │   ├── base.py           # Базовый CRUD
│   │   │   ├── booking.py        # CRUD для бронирований
│   │   │   ├── cafes.py          # CRUD для кафе
│   │   │   ├── dish.py           # CRUD для блюд
│   │   │   ├── media.py          # CRUD для медиафайлов
│   │   │   ├── table.py          # CRUD для столов
│   │   │   ├── timeslot.py       # CRUD для временных слотов
│   │   │   ├── user.py           # CRUD для пользователей
│   │   │   └── __init__.py
│   │   ├── logging/              # Система логирования
│   │   │   ├── decorators.py     # Декораторы для логирования
│   │   │   ├── error_handler.py  # Обработка ошибок
│   │   │   ├── logger.py         # Настройка логгера
│   │   │   ├── middleware.py     # Middleware для HTTP запросов
│   │   │   └── __init__.py
│   │   ├── models/               # SQLAlchemy модели
│   │   │   ├── action.py         # Модель действий
│   │   │   ├── associations.py   # Ассоциативные таблицы
│   │   │   ├── booking.py        # Модель бронирования
│   │   │   ├── cafe.py           # Модель кафе
│   │   │   ├── dish.py           # Модель блюд
│   │   │   ├── media.py          # Модель медиафайлов
│   │   │   ├── table.py          # Модель столов
│   │   │   ├── time_slot.py      # Модель временных слотов
│   │   │   ├── user.py           # Модель пользователя
│   │   │   └── __init__.py
│   │   ├── schemas/              # Pydantic схемы
│   │   │   ├── action.py         # Схемы действий
│   │   │   ├── base.py           # Базовые схемы
│   │   │   ├── booking.py        # Схемы бронирования
│   │   │   ├── cafe.py           # Схемы кафе
│   │   │   ├── dish.py           # Схемы блюд
│   │   │   ├── error.py          # Схемы ошибок
│   │   │   ├── media.py          # Схемы медиафайлов
│   │   │   ├── table.py          # Схемы столов
│   │   │   ├── timeslot.py       # Схемы временных слотов
│   │   │   ├── user.py           # Схемы пользователя
│   │   │   ├── validators.py     # Валидаторы
│   │   │   └── __init__.py
│   │   ├── main.py               # Точка входа
│   │   └── __init__.py
│   ├── alembic/                  # Миграции БД
│   │   ├── versions/             # Файлы миграций
│   │   ├── env.py                # Настройки Alembic
│   │   └── script.py.mako        # Шаблон миграций
│   ├── alembic.ini               # Конфигурация Alembic
│   ├── logs/                     # Логи приложения
│   ├── media/                    # Медиафайлы
│   │   └── images/               # Изображения
│   └── requirements.txt          # Зависимости
├── tests/                        # Автоматизированные тесты
│   ├── conftest.py               # Фикстуры и конфигурация
│   ├── test_validators.py        # Тесты валидаторов
│   ├── test_auth.py              # Тесты авторизации
│   ├── test_user_crud.py         # Тесты CRUD
│   ├── test_user_endpoints.py    # Тесты эндпоинтов
│   └── test_api_validators.py    # Тесты API валидаторов
├── docs/                         # Документация
│   ├── commands.txt              # Полезные команды
│   ├── DEVELOPER_CHECKLIST.md    # Чек-лист для разработчиков
│   ├── ENV_SETUP.md              # Настройка переменных окружения
│   ├── GIT_WORKFLOW.md           # Процесс разработки с Git
│   ├── MIGRATION_RULES.md        # Правила миграций
│   ├── MIGRATIONS.md             # Руководство по миграциям
│   ├── TESTS_README.md           # Руководство по тестам
│   ├── openapi.json              # OpenAPI спецификация (JSON)
│   └── openapi.yml               # OpenAPI спецификация (YAML)
├── infra/                        # Инфраструктурные файлы
│   ├── .env                      # Переменные окружения
│   └── docker-compose.yml        # Docker конфигурация
├── logs/                         # Логи приложения
├── media/                        # Медиафайлы (корневая папка)
├── pytest.ini                    # Конфигурация pytest
├── requirements_style.txt        # Зависимости для стилистики
├── ruff.toml                     # Конфигурация Ruff
└── README.md                     # Документация
```

## Дополнительная документация

- **[Чек-лист для разработчиков](docs/DEVELOPER_CHECKLIST.md)** - быстрый старт и ежедневная работа
- **[Настройка переменных окружения](docs/ENV_SETUP.md)** - детальное описание всех переменных окружения
- **[Автоматизированные тесты (Pytest)](docs/TESTS_README.md)** - полное руководство по pytest тестам
- **[Процесс разработки с Git](docs/GIT_WORKFLOW.md)** - правила работы с ветками и пулл-реквестами
- **[Работа с миграциями](docs/MIGRATIONS.md)** - полное руководство по миграциям базы данных
- **[Правила миграций - Краткая памятка](docs/MIGRATION_RULES.md)** - быстрая справка по работе с миграциями
- **[Полезные команды](docs/commands.txt)** - список часто используемых команд

## Поддержка

При возникновении проблем:

1. Проверьте логи в папке `logs/`
2. Убедитесь, что все переменные окружения настроены
3. Проверьте подключение к базе данных
4. Обратитесь к тимлиду команды