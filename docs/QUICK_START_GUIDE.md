# Быстрый старт системы уведомлений

## 🚀 **Быстрый запуск для разработки**

### **Шаг 1: Запуск инфраструктуры**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra
docker-compose up -d
```

### **Шаг 2: Запуск Celery Worker**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src
python scripts/celery_worker.py
```

### **Шаг 3: Запуск FastAPI**
```bash
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

## ✅ **Проверка работоспособности**

### **Веб-интерфейсы:**
- **FastAPI**: http://localhost:8000
- **Flower (мониторинг Celery)**: http://localhost:5555
- **RabbitMQ Management**: http://localhost:15672 (admin/admin123)

### **Проверка логов Celery Worker:**
В терминале с worker'ом должны быть сообщения:
```
[INFO/MainProcess] Connected to amqp://admin:**@127.0.0.1:5672//
[INFO/MainProcess] celery@worker ready.
```

### **Тестирование системы:**
1. Создайте бронирование через API
2. Проверьте логи worker'а - должны появиться задачи
3. Проверьте Flower - должны отображаться выполненные задачи

## 🔧 **Типичные проблемы и решения**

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

## 📋 **Полезные команды**

### **Мониторинг очередей:**
```bash
docker exec -it cafe_reservation-rabbitmq-1 rabbitmqctl list_queues
```

### **Проверка статуса worker'а:**
```bash
ps aux | grep celery
```

### **Остановка всех сервисов:**
```bash
# Остановить Docker сервисы
cd infra && docker-compose down

# Остановить Celery Worker
Ctrl+C в терминале с worker'ом

# Остановить FastAPI
Ctrl+C в терминале с приложением
```

## 🎯 **Полный рабочий процесс**

```bash
# Терминал 1: Инфраструктура
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra
docker-compose up -d

# Терминал 2: Celery Worker
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2
source venv/bin/activate
cd src
python scripts/celery_worker.py

# Терминал 3: FastAPI
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src
uvicorn app.main:app --reload
```

## 📊 **Что должно работать**

После запуска всех компонентов:

1. **FastAPI** отвечает на http://localhost:8000
2. **Flower** показывает worker'ы на http://localhost:5555
3. **RabbitMQ** управляется через http://localhost:15672
4. **Celery Worker** обрабатывает задачи уведомлений и напоминаний
5. **Создание бронирования** автоматически отправляет уведомления

## 🚨 **Важные моменты**

- **ВСЕГДА активируйте venv** перед запуском Celery Worker
- **Запускайте uvicorn из папки src** для корректных импортов
- **Docker Desktop должен быть запущен** для работы RabbitMQ
- **Порядок запуска важен**: сначала инфраструктура, потом worker, потом API

Система готова к работе! 🎉
