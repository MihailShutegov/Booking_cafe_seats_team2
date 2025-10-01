# Система бронирования мест в кафе

## Описание проекта

FastAPI приложение для управления бронированием мест в кафе с системой аутентификации пользователей и детальным логированием всех операций.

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

Создайте файл `.env` в корне проекта со следующими переменными:

```env
# Основные настройки приложения
SECRET=your-secret-key-here
APP_TITLE=Cafe Reservation System
DESCRIPTION=Application for cafe reservation

# Настройки базы данных
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/cafe_db
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cafe_db
DB_USER=your_db_username
DB_PASSWORD=your_db_password

# Настройки первого суперпользователя
FIRST_SUPERUSER_EMAIL=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin123
FIRST_SUPERUSER_USERNAME=admin
FIRST_SUPERUSER_PHONE=+70000000000
FIRST_SUPERUSER_TG_ID=1

# Настройки JWT
JWT_TOKEN_LIFETIME=3600

# Настройки логирования
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
LOG_ERROR_FILE=logs/errors.log
LOG_ROTATION=1 week
LOG_RETENTION=1 month
LOG_COMPRESSION=zip
LOG_COLORIZE=true
LOG_BACKTRACE=true
LOG_DIAGNOSE=true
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
- **Подробнее см. [MIGRATIONS.md](MIGRATIONS.md)**

### 6. Запуск приложения

```bash
# Запуск в режиме разработки
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Запуск в продакшене
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: http://localhost:8000

## Тестирование API

### 1. Документация API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 2. Основные эндпоинты

#### Аутентификация

```bash
# Логин пользователя
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=admin123"

# Получение информации о текущем пользователе
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

#### Управление пользователями

```bash
# Получение списка пользователей
curl -X GET "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Создание нового пользователя
curl -X POST "http://localhost:8000/users" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "username": "newuser",
    "phone": "+71234567890",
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

### 3. Быстрый тест

Для быстрой проверки работоспособности системы:

```bash
python quick_test.py
```

### 4. Тестовые скрипты

Создайте файл `test_api.py` для автоматического тестирования:

```python
#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://localhost:8000"

def test_login():
    """Тест логина и получения токена"""
    login_data = {
        "username": "admin@example.com",
        "password": "admin123"
    }
    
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
python -m uvicorn src.main:app --reload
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
npx redoc-cli serve openapi.yml
# Открыть в браузере: http://localhost:8080

# Swagger Editor
# Перетащи openapi.yml в окно редактора: https://editor.swagger.io
```

## Структура проекта

```
53_54_booking_cafe_seats_team2/
├── src/                          # Исходный код приложения
│   ├── api/                      # API endpoints
│   │   ├── endpoints/            # Конкретные эндпоинты
│   │   └── routers.py           # Роутеры
│   ├── core/                     # Основная логика
│   │   ├── config.py            # Конфигурация
│   │   ├── db.py                # Настройки БД
│   │   └── user.py              # Настройки пользователей
│   ├── crud/                     # CRUD операции
│   ├── logging/                  # Система логирования
│   │   ├── decorators.py        # Декораторы для логирования
│   │   ├── middleware.py        # Middleware для HTTP запросов
│   │   └── error_handler.py     # Обработка ошибок
│   ├── models/                   # SQLAlchemy модели
│   ├── schemas/                  # Pydantic схемы
│   └── main.py                  # Точка входа
├── alembic/                      # Миграции БД
├── logs/                         # Логи приложения
├── infra/                        # Инфраструктурные файлы
├── requirements.txt              # Зависимости
└── README.md                     # Документация
```

## Дополнительная документация

- **[Чек-лист для разработчиков](DEVELOPER_CHECKLIST.md)** - быстрый старт и ежедневная работа
- **[Настройка переменных окружения](ENV_SETUP.md)** - детальное описание всех переменных окружения
- **[Руководство по тестированию](TESTING.md)** - примеры тестовых запросов и автоматизированное тестирование
- **[Процесс разработки с Git](GIT_WORKFLOW.md)** - правила работы с ветками и пулл-реквестами
- **[Работа с миграциями](MIGRATIONS.md)** - полное руководство по миграциям базы данных
- **[Правила миграций - Краткая памятка](MIGRATION_RULES.md)** - быстрая справка по работе с миграциями

## Поддержка

При возникновении проблем:

1. Проверьте логи в папке `logs/`
2. Убедитесь, что все переменные окружения настроены
3. Проверьте подключение к базе данных
4. Обратитесь к тимлиду команды