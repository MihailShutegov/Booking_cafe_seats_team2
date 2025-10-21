# Чек-лист для разработчиков

## 🚀 Быстрый старт

### 1. Настройка окружения
- [ ] Клонировать репозиторий
- [ ] Создать виртуальное окружение
- [ ] Установить зависимости: `pip install -r src/requirements.txt`
- [ ] Настроить `.env` файл (см. [ENV_SETUP.md](ENV_SETUP.md))
- [ ] Настроить PostgreSQL
- [ ] Применить миграции: `alembic upgrade head`

### 2. Запуск приложения

#### Базовый запуск (без Celery):
- [ ] Запустить приложение: `python -m uvicorn src.main:app --reload`
- [ ] Проверить доступность: http://localhost:8000/docs

#### Полный запуск (с системой уведомлений):

**Шаг 1: Запуск инфраструктуры**
```bash
cd infra
docker-compose up -d
```

**Шаг 2: Запуск Celery Worker**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src
python scripts/celery_worker.py
```

**Шаг 3: Запуск FastAPI**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

### 3. Проверка работоспособности

#### Веб-интерфейсы:
- **FastAPI**: http://localhost:8000
- **Flower (мониторинг Celery)**: http://localhost:5555
- **RabbitMQ Management**: http://localhost:15672 (admin/admin123)

#### Проверка логов Celery Worker:
В терминале с worker'ом должны быть сообщения:
```
[INFO/MainProcess] Connected to amqp://admin:**@127.0.0.1:5672//
[INFO/MainProcess] celery@worker ready.
```

#### Тестирование системы:
1. Создайте бронирование через API
2. Проверьте логи worker'а - должны появиться задачи
3. Проверьте Flower - должны отображаться выполненные задачи

## 🔄 Ежедневная работа

### Перед началом работы
- [ ] `git checkout develop`
- [ ] `git pull origin develop`
- [ ] `alembic upgrade head` (если есть новые миграции)

### Создание новой ветки
- [ ] `git checkout -b feature/описание-функционала`
- [ ] Или `git checkout -b fix/описание-исправления`

### Разработка
- [ ] Вносить изменения в код
- [ ] Проверять стилистику: `ruff check`
- [ ] Исправлять автоматически: `ruff check --fix`
- [ ] Тестировать изменения

### Коммит и пуш
- [ ] `git add .` (только измененные файлы!)
- [ ] `git commit -m "feat: описание изменений"`
- [ ] `git push origin feature/название-ветки`

### Создание пулл-реквеста
- [ ] Создать PR в GitHub/GitLab
- [ ] Base: `develop`, Compare: ваша ветка
- [ ] Заполнить описание изменений
- [ ] Дождаться ревью тимлида

## ⚠️ ВАЖНЫЕ ПРАВИЛА

### Миграции БД
- ✅ **Изменяйте модели через пулл-реквесты**
- ❌ **НЕ пушите файлы миграций** в репозиторий
- ❌ **НЕ пушите миграции в develop** - только тимлид
- ✅ **Получайте официальные миграции** через `git pull` + `alembic upgrade head`
- ✅ **Сообщайте тимлиду** о необходимости миграций после мержа пулл-реквеста

### Файлы в репозитории
- ❌ **НЕ пушите**: `.env`, `logs/`, `__pycache__/`, `*.pyc`
- ❌ **НЕ пушите**: файлы миграций, БД, картинки, видео
- ✅ **Пушите только**: исходный код, документацию, конфиги

### Ветки и PR
- ✅ **Все слияния через пулл-реквесты**
- ✅ **Ревью тимлида обязательно**
- ✅ **Синхронизация с develop перед PR**
- ✅ **Проверка работоспособности перед PR**

## 🛠️ Полезные команды

### Git
```bash
# Обновление develop
git checkout develop && git pull origin develop

# Создание ветки
git checkout -b feature/название

# Синхронизация с develop
git merge develop
# или
git rebase develop
```

### Миграции
```bash
# Применение миграций
alembic upgrade head

# Проверка состояния
alembic current

# История миграций
alembic history
```

### Тестирование
```bash
# Быстрый тест
python quick_test.py

# Проверка стилистики
ruff check
ruff check --fix

# Запуск приложения
python -m uvicorn src.main:app --reload
```

### Логи
```bash
# Просмотр логов
tail -f logs/app.log

# Только ошибки
tail -f logs/errors.log
```

## 📚 Документация

- **[README.md](README.md)** - основная документация
- **[ENV_SETUP.md](ENV_SETUP.md)** - настройка переменных окружения
- **[GIT_WORKFLOW.md](GIT_WORKFLOW.md)** - процесс разработки
- **[MIGRATIONS.md](MIGRATIONS.md)** - работа с миграциями
- **[TESTING.md](TESTING.md)** - тестирование API

## 🔧 Типичные проблемы и решения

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

### **Полезные команды**

#### Мониторинг очередей:
```bash
docker exec -it cafe_reservation-rabbitmq-1 rabbitmqctl list_queues
```

#### Проверка статуса worker'а:
```bash
ps aux | grep celery
```

#### Остановка всех сервисов:
```bash
# Остановить Docker сервисы
cd infra && docker-compose down

# Остановить Celery Worker
Ctrl+C в терминале с worker'ом

# Остановить FastAPI
Ctrl+C в терминале с приложением
```

## 🆘 Если что-то не работает

1. **Проверьте логи**: `tail -f logs/app.log`
2. **Проверьте подключение к БД**: `alembic current`
3. **Проверьте переменные окружения**: `.env` файл
4. **Обратитесь к тимлиду**

## 📞 Контакты

При проблемах обращайтесь к тимлиду команды.
