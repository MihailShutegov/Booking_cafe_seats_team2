# GitHub Secrets Setup Guide

Полная инструкция по настройке GitHub Secrets для CI/CD pipeline.

## Где добавлять секреты

Перейдите в репозиторий:
```
Settings → Secrets and variables → Actions → New repository secret
```

---

## 1. Docker Hub (для сборки и публикации образов)

### `DOCKERHUB_USERNAME`
**Описание**: Ваш username в Docker Hub
**Пример**: `myusername`

### `DOCKERHUB_TOKEN`
**Описание**: Access Token для Docker Hub
**Как получить**:
1. Перейти на Docker Hub → Account Settings → Security
2. Нажать "New Access Token"
3. Скопировать сгенерированный токен

---

## 2. SSH доступ к серверу (для деплоя)

### `SERVER_HOST`
**Описание**: IP адрес или домен сервера
**Пример**: `123.45.67.89` или `server.example.com`

### `SERVER_USER`
**Описание**: Username для SSH подключения
**Пример**: `ubuntu` или `root`

### `SSH_PRIVATE_KEY`
**Описание**: Приватный SSH ключ для подключения к серверу
**Как получить**:
```bash
cat ~/.ssh/id_rsa
```
**Важно**: Скопировать весь текст файла, включая строки:
```
-----BEGIN OPENSSH PRIVATE KEY-----
...
-----END OPENSSH PRIVATE KEY-----
```

### `SERVER_PORT` (опционально)
**Описание**: Порт SSH (если не 22)
**Значение по умолчанию**: `22`

---

## 3. Настройки приложения

### `APP_SECRET`
**Описание**: Секретный ключ для JWT токенов
**Требования**: Минимум 32 символа, случайная строка
**Пример**: `super-secret-key-min-32-characters-long-12345678`
**Генерация**:
```bash
openssl rand -hex 32
```

### `SUPERUSER_EMAIL`
**Описание**: Email первого суперпользователя
**Пример**: `admin@example.com`

### `SUPERUSER_PASSWORD`
**Описание**: Пароль первого суперпользователя
**Требования**: Минимум 8 символов
**Пример**: `SecurePass123!`

---

## 4. PostgreSQL (база данных)

### `POSTGRES_USER`
**Описание**: Имя пользователя PostgreSQL
**Рекомендация**: `postgres`

### `POSTGRES_PASSWORD`
**Описание**: Пароль для PostgreSQL
**Пример**: `P0stgr3sS3cur3P@ss`
**Генерация**:
```bash
openssl rand -base64 24
```

### `POSTGRES_DB`
**Описание**: Имя базы данных
**Рекомендация**: `cafe_reservation_system`

---

## 5. PgAdmin (веб-интерфейс БД)

### `PGADMIN_EMAIL`
**Описание**: Email для входа в PgAdmin
**Пример**: `admin@example.com`

### `PGADMIN_PASSWORD`
**Описание**: Пароль для PgAdmin
**Пример**: `Pgadm1nP@ss`

---

## 6. Redis (кэш)

### `REDIS_PASSWORD`
**Описание**: Пароль для Redis
**Примечание**: Можно оставить пустым, но рекомендуется установить
**Пример**: `R3d1sP@ssw0rd`
**Пустое значение**: Просто оставить поле пустым при создании секрета

---

## 7. RabbitMQ (очередь задач)

### `RABBITMQ_USER`
**Описание**: Имя пользователя RabbitMQ
**Рекомендация**: `admin`

### `RABBITMQ_PASSWORD`
**Описание**: Пароль для RabbitMQ
**Пример**: `R@bb1tMQP@ss`

---

## 8. Flower (мониторинг Celery)

### `FLOWER_USER`
**Описание**: Имя пользователя для Flower
**Рекомендация**: `admin`

### `FLOWER_PASSWORD`
**Описание**: Пароль для Flower
**Пример**: `Fl0w3rP@ss`

---

## Чеклист секретов

### Обязательные (18 секретов):
- [ ] `DOCKERHUB_USERNAME`
- [ ] `DOCKERHUB_TOKEN`
- [ ] `SERVER_HOST`
- [ ] `SERVER_USER`
- [ ] `SSH_PRIVATE_KEY`
- [ ] `APP_SECRET`
- [ ] `SUPERUSER_EMAIL`
- [ ] `SUPERUSER_PASSWORD`
- [ ] `POSTGRES_USER`
- [ ] `POSTGRES_PASSWORD`
- [ ] `POSTGRES_DB`
- [ ] `PGADMIN_EMAIL`
- [ ] `PGADMIN_PASSWORD`
- [ ] `REDIS_PASSWORD`
- [ ] `RABBITMQ_USER`
- [ ] `RABBITMQ_PASSWORD`
- [ ] `FLOWER_USER`
- [ ] `FLOWER_PASSWORD`

### Опциональные:
- [ ] `SERVER_PORT` (если SSH не на порту 22)

---

## Важные замечания

### Безопасность
1. **Не используйте одинаковые пароли** для разных сервисов
2. **APP_SECRET** должен быть минимум 32 символа
3. **Используйте сильные пароли** (буквы, цифры, спецсимволы)
4. **Никогда не комитьте секреты** в Git

### SSH ключ
- Вставляйте **весь текст** файла приватного ключа
- Включая строки `-----BEGIN` и `-----END`
- Без лишних пробелов в начале/конце

### Redis Password
- Можно оставить **пустым** (просто пустое поле)
- Но **рекомендуется установить** для безопасности

### Файл .env на сервере
На сервере в директории `~/cafe-reservation/infra/` должен быть файл `.env` с теми же значениями:
```bash
# Пример структуры .env на сервере
SECRET=<значение APP_SECRET>
FIRST_SUPERUSER_EMAIL=<значение SUPERUSER_EMAIL>
FIRST_SUPERUSER_PASSWORD=<значение SUPERUSER_PASSWORD>
USER_PASSWORD_MIN_LEN=8
JWT_TOKEN_LIFETIME=3600

POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_USER=<значение POSTGRES_USER>
POSTGRES_PASSWORD=<значение POSTGRES_PASSWORD>
POSTGRES_DB=<значение POSTGRES_DB>

PGADMIN_DEFAULT_EMAIL=<значение PGADMIN_EMAIL>
PGADMIN_DEFAULT_PASSWORD=<значение PGADMIN_PASSWORD>
PGADMIN_PORT=5050

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=<значение REDIS_PASSWORD>
REDIS_DB=0

RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
RABBITMQ_USER=<значение RABBITMQ_USER>
RABBITMQ_PASSWORD=<значение RABBITMQ_PASSWORD>

CELERY_BROKER_URL=amqp://<RABBITMQ_USER>:<RABBITMQ_PASSWORD>@rabbitmq:5672//

FLOWER_PORT=5555
FLOWER_USER=<значение FLOWER_USER>
FLOWER_PASSWORD=<значение FLOWER_PASSWORD>

NGINX_PORT=80

DOCKER_IMAGE=будет_обновлено_автоматически
```

---

## Генерация безопасных паролей

### Linux/macOS:
```bash
# Случайная строка (32 символа hex)
openssl rand -hex 32

# Случайная строка (base64)
openssl rand -base64 24

# UUID
uuidgen
```

### Python:
```python
import secrets
print(secrets.token_urlsafe(32))
```

---

## Проверка после добавления

После добавления всех секретов:

1. Проверьте список секретов в `Settings → Secrets and variables → Actions`
2. Убедитесь, что все 18 обязательных секретов добавлены
3. Создайте Pull Request в ветку `develop`
4. После прохождения тестов сделайте merge
5. Автоматически запустится деплой на production сервер

---

## Troubleshooting

### Ошибка: "DOCKERHUB_USERNAME is empty"
**Решение**: Проверьте, что секрет добавлен без опечаток в названии

### Ошибка: "Permission denied (publickey)"
**Решение**:
- Проверьте, что `SSH_PRIVATE_KEY` содержит правильный ключ
- Проверьте, что публичный ключ добавлен на сервер в `~/.ssh/authorized_keys`

### Ошибка: "docker: invalid reference format"
**Решение**: Проверьте, что `DOCKERHUB_USERNAME` не содержит пробелов или спецсимволов

### Деплой не запускается
**Решение**:
- Убедитесь, что merge сделан в ветку `develop` (не в другую ветку)
- Проверьте логи GitHub Actions

---

## Дополнительная информация

- [Docker Hub Access Tokens](https://docs.docker.com/docker-hub/access-tokens/)
- [GitHub Encrypted Secrets](https://docs.github.com/en/actions/security-guides/encrypted-secrets)
- [SSH Key Generation](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent)

---

**Создано**: 2025-10-24
**Версия**: 1.0
**Проект**: Cafe Reservation System CI/CD
