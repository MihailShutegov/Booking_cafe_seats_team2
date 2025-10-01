# Настройка переменных окружения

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

## Важные замечания:

1. **SECRET** - должен быть уникальным и сложным ключом для JWT токенов
2. **DATABASE_URL** - полный URL подключения к PostgreSQL
3. **DB_* переменные** - альтернативный способ настройки БД
4. **FIRST_SUPERUSER_*** - данные для создания первого администратора
5. **LOG_*** - настройки системы логирования

## Безопасность:

- Никогда не коммитьте файл `.env` в репозиторий
- Используйте сложные пароли для базы данных
- Регулярно меняйте SECRET ключ
