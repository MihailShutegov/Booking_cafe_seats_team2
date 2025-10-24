# Система бронирования мест в кафе

## 🌐 Быстрый доступ к Production

**Production сервер**: http://51.250.27.132

- **API документация**: http://51.250.27.132/docs
- **ReDoc**: http://51.250.27.132/redoc  
- **PgAdmin**: http://51.250.27.132:5050
- **RabbitMQ Management**: http://51.250.27.132:15672
- **Flower (Celery monitoring)**: http://51.250.27.132:5555
- **Media files**: http://51.250.27.132/media/

## Описание проекта

FastAPI приложение для управления бронированием мест в кафе с системой аутентификации пользователей, уведомлениями и детальным логированием всех операций.

### Основная функциональность

- **Управление кафе** - создание и редактирование информации о кафе (название, адрес, описание, фото)
- **Управление столами** - добавление столов с указанием количества мест и описанием
- **Временные слоты** - настройка расписания работы кафе и доступных интервалов для бронирования
- **Система бронирования** - бронирование столов на определенное время с указанием количества гостей
- **Меню кафе** - управление блюдами (название, описание, цена, фото)
- **Медиафайлы** - загрузка и обработка изображений для кафе и блюд
- **Пользователи и роли** - регистрация, аутентификация, управление правами доступа
- **Действия и акции** - создание специальных предложений для кафе
- **Система уведомлений** - автоматические уведомления и напоминания через Celery
- **Кеширование** - Redis кеширование для повышения производительности
- **Логирование** - детальное логирование всех операций в системе

### 🚀 Новые возможности

- **Production готовность** - полная настройка CI/CD с автоматическим деплоем
- **Docker Hub интеграция** - автоматическая сборка и публикация образов
- **Мониторинг и логирование** - Flower для Celery, детальные логи всех операций
- **Кеширование API** - Redis кеширование для повышения производительности
- **Автоматические тесты** - 134+ теста с покрытием всех модулей
- **Безопасность** - JWT токены, хеширование паролей, валидация данных
- **Масштабируемость** - асинхронная архитектура, горизонтальное масштабирование

## Технологический стек

- **Python 3.12+**
- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с базой данных
- **PostgreSQL** - основная база данных
- **Redis** - кеширование
- **Celery** - асинхронные задачи и уведомления
- **RabbitMQ** - брокер сообщений
- **Alembic** - миграции базы данных
- **FastAPI Users** - система аутентификации
- **Loguru** - система логирования
- **Pydantic** - валидация данных
- **Ruff** - линтер и форматтер кода

## Быстрый старт

### 1. Клонирование и настройка

```bash
# Клонирование репозитория
git clone <repository-url>
cd 53_54_booking_cafe_seats_team2

# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r src/requirements.txt
```

### 2. Настройка переменных окружения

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

# Redis settings
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
REDIS_CACHE_TTL=1800

# Celery settings
CELERY_BROKER_URL=amqp://admin:admin123@localhost:5672//
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

### 3. Настройка базы данных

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
```

**⚠️ ВАЖНО: Создание новых миграций**
- **Модели обновляются через пулл-реквесты** - изменяйте код, создавайте PR
- **Миграции делает только тимлид** - он пушит миграции в develop
- **НЕ пушите файлы миграций** в репозиторий (они в .gitignore)
- **При получении новых миграций** от тимлида выполните `alembic upgrade head`

### 4. Запуск приложения

#### Базовый запуск (без Celery):

```bash
# Запуск в режиме разработки
cd src
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Полный запуск (с системой уведомлений):

**Терминал 1: Запуск инфраструктуры**
```bash
cd infra
docker-compose up -d
```

**Терминал 2: Запуск Celery Worker**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src
python scripts/celery_worker.py
```

**Терминал 3: Запуск FastAPI**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

### 5. Проверка работоспособности

#### Веб-интерфейсы (локальная разработка):
- **FastAPI**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Flower (мониторинг Celery)**: http://localhost:5555
- **RabbitMQ Management**: http://localhost:15672 (admin/admin123)

#### Production сервер:
- **API документация**: http://51.250.27.132/docs
- **ReDoc**: http://51.250.27.132/redoc
- **PgAdmin**: http://51.250.27.132:5050
- **RabbitMQ Management**: http://51.250.27.132:15672
- **Flower (Celery monitoring)**: http://51.250.27.132:5555
- **Media files**: http://51.250.27.132/media/

#### Проверка логов Celery Worker:
В терминале с worker'ом должны быть сообщения:
```
[INFO/MainProcess] Connected to amqp://admin:**@127.0.0.1:5672//
[INFO/MainProcess] celery@worker ready.
```

## API Endpoints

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

### Аутентификация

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

## Система уведомлений и напоминаний

### Компоненты системы

1. **Уведомления (notifications)**
   - Уведомления менеджерам кафе о новых/измененных/отмененных бронированиях
   - Уведомления администраторам системы
   - Высокий приоритет (queue: notifications, priority: 9)

2. **Напоминания (reminders)**
   - Напоминания пользователям о предстоящих бронированиях
   - Планирование напоминаний за день, час и 15 минут до бронирования
   - Отмена напоминаний при отмене бронирования
   - Средний приоритет (queue: reminders, priority: 5)

### Мониторинг

- **Flower**: http://localhost:5555 - мониторинг Celery задач
- **RabbitMQ Management**: http://localhost:15672 - управление очередями

## Автоматизированное тестирование

Проект включает комплексный набор автоматизированных тестов с использованием **pytest**.

### Быстрый старт тестирования

```bash
# Установка зависимостей для тестирования
pip install pytest-asyncio httpx

# Создание тестовой БД
psql -U postgres
CREATE DATABASE cafe_eservation_system_test;
GRANT ALL PRIVILEGES ON DATABASE cafe_eservation_system_test TO your_user;

# Запуск тестов
pytest tests/ -v

# Запуск с покрытием кода
pytest tests/ --cov=src/app --cov-report=html
```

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

## Система кеширования

### Redis кеширование

Система кеширования реализована с использованием Redis для повышения производительности API:

- **Кеширование GET запросов** - автоматическое кеширование ответов
- **Инвалидация кеша** - автоматическая очистка при изменениях данных
- **Изоляция по пользователям** - разные кеши для разных ролей
- **Настраиваемое TTL** - время жизни кеша

### Запуск Redis

```bash
# Через Docker Compose
cd infra
docker-compose up -d redis

# Проверка статуса
docker-compose exec redis redis-cli ping
```

## Процесс разработки

### Работа с ветками и пулл-реквестами

#### ❗️ ВАЖНЫЕ ПРАВИЛА:

1. **ВСЕ слияния делаются исключительно через ПУЛЛ РЕКВЕСТЫ**, которые должен посмотреть как минимум тимлид команды.

2. **Ветка main** предназначена для "вылизанного" рабочего кода, который демонстрируется/передается заказчику.

3. **Ветка develop** является основной для работы. Все свои ветки делаем исключительно от ветки develop.

4. **В репозиторий должны пушится только те файлы, которые вы правили.** Другие вспомогательные файлы (БД, картинки, видео и т.п.) в коммиты не включаем.

5. **Именование веток:**
   - `feature/<краткое описание функционала>` - ветка для нового функционала
   - `fix/<краткое описание исправления>` - ветка для корректировки/правки уже сделанного функционала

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
python -m uvicorn app.main:app --reload
# Выполнение тестовых запросов

# Коммит изменений
git add .
git commit -m "feat: add user authentication system"
```

#### 3. Создание пулл-реквеста

```bash
# Пуш ветки в удаленный репозиторий
git push origin feature/user-authentication
```

Затем в интерфейсе GitHub/GitLab создать пулл-реквест:
- **Base branch**: `develop`
- **Compare branch**: `feature/user-authentication`
- **Title**: Краткое описание изменений
- **Description**: Детальное описание того, что было сделано

## Типичные проблемы и решения

### **Ошибка: "No module named celery"**
```bash
# Решение: активировать виртуальное окружение
source venv/bin/activate
```

### **Ошибка: "Cannot connect to Docker daemon"**
```bash
# Решение: запустить Docker Desktop
open -a Docker
```

### **Ошибка: "ModuleNotFoundError: No module named 'app'"**
```bash
# Решение: запускать uvicorn из папки src
cd src
uvicorn app.main:app --reload
```

### **Задачи не обрабатываются**
```bash
# Проверить статус RabbitMQ
docker exec -it cafe_reservation-rabbitmq-1 rabbitmqctl list_queues

# Проверить статус worker'а
ps aux | grep celery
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
│   │   │   ├── redis.py          # Redis кеширование
│   │   │   ├── simple_cache.py   # Простое кеширование
│   │   │   ├── celery_app.py     # Конфигурация Celery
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
│   │   ├── services/             # Бизнес-логика
│   │   │   ├── notification_service.py # Сервис уведомлений
│   │   │   └── __init__.py
│   │   ├── tasks/                # Celery задачи
│   │   │   ├── notifications.py # Задачи уведомлений
│   │   │   ├── reminders.py     # Задачи напоминаний
│   │   │   └── __init__.py
│   │   ├── scripts/              # Утилиты и скрипты
│   │   │   ├── celery_worker.py  # Запуск Celery worker
│   │   │   ├── flower_monitor.py # Запуск Flower мониторинга
│   │   │   └── test_celery_tasks.py # Тестирование задач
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
│   ├── DEVELOPER_CHECKLIST.md   # Чек-лист для разработчиков
│   ├── ENV_SETUP.md              # Настройка переменных окружения
│   ├── GIT_WORKFLOW.md           # Процесс разработки с Git
│   ├── MIGRATIONS.md             # Руководство по миграциям
│   ├── TESTS_README.md           # Руководство по тестам
│   ├── CELERY_SETUP.md           # Настройка Celery
│   ├── CELERY_IMPLEMENTATION_SUMMARY.md # Обзор реализации Celery
│   ├── DOCKER_COMPOSE_USAGE.md   # Использование Docker Compose
│   ├── REDIS_CACHE_SETUP.md      # Настройка Redis кеширования
│   ├── CICD_QUICK_REFERENCE.md   # Быстрый справочник по CI/CD
│   ├── GITHUB_SECRETS_SETUP.md   # Настройка секретов для CI/CD
│   ├── PRESENTATION.md           # Презентация проекта
│   ├── improved_cafe_presentation.html # Улучшенная HTML презентация
│   ├── presentation.html         # HTML презентация
│   ├── openapi.json              # OpenAPI спецификация (JSON)
│   ├── openapi.yml               # OpenAPI спецификация (YAML)
│   └── review/                   # Ревью эндпоинтов
│       ├── actions.md            # Ревью эндпоинтов действий
│       ├── booking.md            # Ревью эндпоинтов бронирования
│       ├── cafes.md              # Ревью эндпоинтов кафе
│       ├── dish.md               # Ревью эндпоинтов блюд
│       ├── media.md              # Ревью эндпоинтов медиа
│       ├── table.md              # Ревью эндпоинтов столов
│       ├── timeslot.md           # Ревью эндпоинтов временных слотов
│       └── user.md               # Ревью эндпоинтов пользователей
├── infra/                        # Инфраструктурные файлы
│   ├── .env                      # Переменные окружения
│   ├── docker-compose.yml        # Docker конфигурация (dev)
│   ├── docker-compose.prod.yml   # Production конфигурация
│   ├── docker-compose.prod.hub.yml # Production с Docker Hub
│   ├── Dockerfile.prod           # Production Dockerfile
│   ├── nginx.conf                # Nginx конфигурация
│   ├── entrypoint.sh             # Entrypoint скрипт
│   ├── README.prod.md            # Production руководство
│   ├── QUICK_START.md            # Быстрый старт production
│   └── DOCKER_HUB_GUIDE.md       # Руководство по Docker Hub
├── logs/                         # Логи приложения
├── media/                        # Медиафайлы (корневая папка)
├── .github/                      # GitHub Actions
│   └── workflows/
│       ├── main.yml              # Основной CI/CD workflow
│       └── style_check.yml       # Проверка стилистики кода
├── pytest.ini                   # Конфигурация pytest
├── requirements_style.txt        # Зависимости для стилистики
├── ruff.toml                     # Конфигурация Ruff
└── README.md                     # Документация
```

## CI/CD и Production

### Автоматическое развертывание

Проект настроен для автоматического развертывания через GitHub Actions:

- **Стилистика кода**: Автоматическая проверка Ruff при каждом PR
- **Docker Hub**: Автоматическая сборка и публикация образов
- **Production деплой**: Автоматическое развертывание на сервер при мерже в develop

### Docker Hub образы

- **Образ**: `alexeyfilichkin/cafe-reservation:latest`
- **Версионирование**: Поддержка тегов (v1.0.0, latest)
- **Быстрое развертывание**: Один образ для всех сервисов (backend, celery_worker, flower)

### Production инфраструктура

- **8 контейнеризированных сервисов**: PostgreSQL, Redis, RabbitMQ, FastAPI, Celery, Flower, PgAdmin, Nginx
- **Health checks**: Автоматическая проверка состояния всех сервисов
- **Persistent volumes**: Сохранение данных БД, кеша и медиафайлов
- **Nginx reverse proxy**: Раздача статики и проксирование API

## Дополнительная документация

### Основная документация
- **[Чек-лист для разработчиков](docs/DEVELOPER_CHECKLIST.md)** - быстрый старт и ежедневная работа
- **[Настройка переменных окружения](docs/ENV_SETUP.md)** - детальное описание всех переменных окружения
- **[Автоматизированные тесты (Pytest)](docs/TESTS_README.md)** - полное руководство по pytest тестам
- **[Процесс разработки с Git](docs/GIT_WORKFLOW.md)** - правила работы с ветками и пулл-реквестами
- **[Работа с миграциями](docs/MIGRATIONS.md)** - полное руководство по миграциям базы данных

### Системы и интеграции
- **[Настройка Celery](docs/CELERY_SETUP.md)** - настройка системы уведомлений
- **[Использование Docker Compose](docs/DOCKER_COMPOSE_USAGE.md)** - работа с Docker
- **[Настройка Redis кеширования](docs/REDIS_CACHE_SETUP.md)** - настройка кеширования
- **[CI/CD Quick Reference](docs/CICD_QUICK_REFERENCE.md)** - быстрый справочник по CI/CD

### Production и DevOps
- **[Production Deployment](infra/README.prod.md)** - полное руководство по production развертыванию
- **[Docker Hub Guide](infra/DOCKER_HUB_GUIDE.md)** - публикация образов на Docker Hub
- **[GitHub Secrets Setup](docs/GITHUB_SECRETS_SETUP.md)** - настройка секретов для CI/CD
- **[Quick Start Production](infra/QUICK_START.md)** - быстрый старт для production

### Презентация и обзор
- **[Презентация проекта](docs/PRESENTATION.md)** - обзор проекта и архитектуры
- **[Улучшенная презентация](docs/improved_cafe_presentation.html)** - интерактивная HTML презентация

## Поддержка

При возникновении проблем:

1. **Проверьте логи**: `tail -f logs/app.log`
2. **Проверьте подключение к БД**: `alembic current`
3. **Проверьте переменные окружения**: `.env` файл
4. **Проверьте статус сервисов**: Docker, Redis, RabbitMQ
5. **Обратитесь к тимлиду команды**

## Лицензия

Проект разработан в рамках учебного курса по FastAPI и современным веб-технологиям.