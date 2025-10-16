# Процесс запуска брокера и Celery

## Обзор архитектуры

Система уведомлений и напоминаний состоит из нескольких компонентов, которые запускаются независимо:

1. **RabbitMQ** - брокер сообщений (Docker контейнер)
2. **Celery Worker** - обработчик задач (отдельный процесс)
3. **Flower** - веб-интерфейс мониторинга (Docker контейнер)
4. **FastAPI приложение** - основное приложение (отдельный процесс)

## Пошаговый процесс запуска

### 1. Запуск инфраструктуры (RabbitMQ + Flower)

```bash
cd infra
docker-compose up -d
```

#### Что происходит:
- **RabbitMQ** запускается в Docker контейнере
  - Порт 5672 (AMQP) - для Celery
  - Порт 15672 (Management UI) - веб-интерфейс
  - Автоматически создаются очереди `notifications` и `reminders`
  
- **Flower** запускается в Docker контейнере
  - Порт 5555 - веб-интерфейс мониторинга
  - Подключается к RabbitMQ для мониторинга

### 2. Запуск Celery Worker

```bash
cd src
python scripts/celery_worker.py
```

#### Что происходит:
- Загружается конфигурация Celery из `app.core.celery_app`
- Подключается к RabbitMQ брокеру
- Регистрирует задачи из модулей `notifications` и `reminders`
- Начинает слушать очереди `notifications` и `reminders`
- Готов обрабатывать задачи

### 3. Запуск FastAPI приложения

```bash
cd src
uvicorn app.main:app --reload
```

#### Что происходит:
- Запускается основное FastAPI приложение
- При создании/обновлении/отмене бронирования отправляются задачи в Celery
- FastAPI не ждет выполнения задач - они обрабатываются асинхронно

## Схема взаимодействия

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │    │   RabbitMQ      │    │  Celery Worker  │
│                 │    │   (Broker)      │    │                 │
│ - Создание      │───▶│ - notifications │───▶│ - Обработка     │
│   бронирования  │    │ - reminders     │    │   уведомлений   │
│                 │    │                 │    │ - Обработка     │
│ - Отправка      │    │ - Очереди с     │    │   напоминаний   │
│   задач в       │    │   приоритетами  │    │                 │
│   Celery        │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Flower        │    │   PostgreSQL    │    │   Логи          │
│   (Мониторинг)  │    │   (База данных) │    │   (Результаты)  │
│                 │    │                 │    │                 │
│ - Мониторинг    │    │ - Хранение      │    │ - Успешные      │
│   задач         │    │   данных        │    │   отправки      │
│ - Статистика    │    │                 │    │ - Ошибки        │
│ - Управление    │    │                 │    │ - Повторные     │
│                 │    │                 │    │   попытки       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Автоматический запуск

### Вариант 1: Ручной запуск (рекомендуется для разработки)
```bash
# Терминал 1: Инфраструктура (RabbitMQ + Flower)
cd infra && docker-compose up -d

# Терминал 2: Celery Worker (ВАЖНО: активировать venv!)
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src && python scripts/celery_worker.py

# Терминал 3: FastAPI
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

### Вариант 2: Автоматический запуск (рекомендуется для продакшена)

Можно создать скрипт для автоматического запуска всех компонентов:

```bash
#!/bin/bash
# start_all.sh

# Запуск инфраструктуры
cd infra
docker-compose up -d

# Ожидание готовности RabbitMQ
sleep 10

# Запуск Celery Worker в фоне (ВАЖНО: активировать venv!)
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src
nohup python scripts/celery_worker.py > celery.log 2>&1 &

# Запуск FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Проверка работоспособности

### 1. Проверка RabbitMQ
```bash
# Проверка статуса
docker exec -it cafe_reservation-rabbitmq-1 rabbitmq-diagnostics ping

# Просмотр очередей
docker exec -it cafe_reservation-rabbitmq-1 rabbitmqctl list_queues

# Веб-интерфейс: http://localhost:15672
# Логин: admin, Пароль: admin123
```

### 2. Проверка Celery Worker
```bash
# В логах worker'а должно быть:
# [INFO/MainProcess] Connected to amqp://admin:**@localhost:5672//
# [INFO/MainProcess] mingle: searching for neighbors
# [INFO/MainProcess] mingle: all alone
# [INFO/MainProcess] celery@worker ready.
```

### 3. Проверка Flower
```bash
# Веб-интерфейс: http://localhost:5555
# Должны отображаться:
# - Активные worker'ы
# - Очереди задач
# - Статистика выполнения
```

### 4. Тестирование системы
```bash
cd src
python scripts/test_celery_tasks.py
```

## Порядок запуска (важно!)

1. **Сначала** - RabbitMQ (брокер)
2. **Затем** - Celery Worker (подключается к брокеру)
3. **Потом** - FastAPI (отправляет задачи в брокер)
4. **Опционально** - Flower (мониторинг)

## Остановка системы

```bash
# Остановка Celery Worker
Ctrl+C в терминале с worker'ом

# Остановка FastAPI
Ctrl+C в терминале с приложением

# Остановка инфраструктуры
cd infra
docker-compose down
```

## Возможные проблемы

### 1. RabbitMQ не запускается
- Проверить, что порты 5672 и 15672 свободны
- Проверить переменные окружения в `.env`

### 2. Celery Worker не подключается
- Убедиться, что RabbitMQ запущен
- Проверить URL брокера в конфигурации

### 3. Задачи не выполняются
- Проверить, что worker слушает нужные очереди
- Проверить логи worker'а на ошибки

## Заключение

Система уведомлений и напоминаний работает как **распределенная система** с несколькими независимыми компонентами. Каждый компонент можно запускать и останавливать независимо, что обеспечивает гибкость и надежность системы.
