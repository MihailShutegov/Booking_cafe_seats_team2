# Руководство по публикации образа на Docker Hub

## Что такое Docker Hub?

Docker Hub - это облачный реестр для хранения и распространения Docker образов. После загрузки образа на Docker Hub, его можно скачивать и использовать на любом сервере без необходимости пересборки.

## Преимущества использования Docker Hub

✅ **Один образ для всех сервисов** - backend, celery_worker и flower используют один образ
✅ **Быстрое развертывание** - не нужно собирать образ на сервере
✅ **Версионирование** - можно хранить разные версии образа
✅ **CI/CD интеграция** - легко интегрировать в пайплайны
✅ **Управление через .env** - имя образа задается в переменной окружения

---

## 🎯 Быстрый старт

```bash
# 1. Авторизуйтесь
docker login

# 2. Соберите образ
docker build -f infra/Dockerfile.prod -t alexeyfilichkin/cafe-reservation:latest .

# 3. Загрузите на Docker Hub
docker push alexeyfilichkin/cafe-reservation:latest

# 4. Укажите образ в .env файле (infra/.env)
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest

# 5. Используйте на любом сервере
cd infra
docker-compose -f docker-compose.prod.hub.yml up -d
```

---

## Пошаговая инструкция

### Шаг 1: Регистрация на Docker Hub

1. Перейдите на https://hub.docker.com/
2. Нажмите "Sign Up"
3. Создайте аккаунт (запомните ваш username!)

### Шаг 2: Авторизация в Docker через терминал

```bash
docker login
```

Введите:
- **Username**: ваш username с Docker Hub
- **Password**: ваш пароль

После успешной авторизации увидите: `Login Succeeded`

### Шаг 3: Сборка образа с правильным тегом

**ВАЖНО:** Образ должен иметь имя формата `username/repository:tag`

```bash
# Перейдите в корень проекта
cd /Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2

# Соберите образ (замените YOUR_USERNAME на ваш Docker Hub username)
docker build -f infra/Dockerfile.prod -t YOUR_USERNAME/cafe-reservation:latest .
```

**Пример с конкретным username:**
```bash
docker build -f infra/Dockerfile.prod -t alexey/cafe-reservation:latest .
```

**Версионирование (опционально):**
```bash
# Можно добавить версию вместо latest
docker build -f infra/Dockerfile.prod -t alexeyfilichkin/cafe-reservation:v1.0.0 .

# Или создать несколько тегов
docker build -f infra/Dockerfile.prod -t alexey/cafe-reservation:latest -t alexey/cafe-reservation:v1.0.0 .
```

### Шаг 4: Проверка образа

```bash
# Просмотр списка локальных образов
docker images | grep cafe-reservation
# Удаление локальных образов
docker rmi alexeyfilichkin/cafe-reservation:v1.0.0
```

Вы должны увидеть что-то вроде:
```
alexey/cafe-reservation    latest    abc123def456    2 minutes ago    450MB
```

### Шаг 5: Загрузка образа на Docker Hub

```bash
docker push alexeyfilichkin/cafe-reservation:v1.0.0
```

**Пример:**
```bash
docker push alexey/cafe-reservation:latest
```

Процесс загрузки займет несколько минут. Вы увидите прогресс:
```
The push refers to repository [docker.io/alexey/cafe-reservation]
a1b2c3d4e5f6: Pushed
...
latest: digest: sha256:abc123... size: 3045
```

### Шаг 6: Проверка на Docker Hub

1. Откройте https://hub.docker.com/
2. Войдите в аккаунт
3. Перейдите в "Repositories"
4. Вы должны увидеть `cafe-reservation`

---

## Использование образа из Docker Hub

### Вариант 1: Использовать готовый docker-compose.prod.hub.yml

1. Откройте файл `infra/.env`
2. Укажите имя вашего образа в переменной `DOCKER_IMAGE`:

```env
# Docker Image
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest
```

Файл `docker-compose.prod.hub.yml` автоматически использует эту переменную:
```yaml
backend:
  image: ${DOCKER_IMAGE}  # Берется из .env

celery_worker:
  image: ${DOCKER_IMAGE}  # Берется из .env

flower:
  image: ${DOCKER_IMAGE}  # Берется из .env
```

**Преимущества этого подхода:**
- ✅ Не нужно редактировать docker-compose файл
- ✅ Легко переключаться между версиями образа
- ✅ Можно использовать разные образы для разных окружений
- ✅ Один источник правды - `.env` файл

### Вариант 2: Запуск на сервере

На любом сервере с Docker:

```bash
# 1. Скопируйте необходимые файлы на сервер
scp -r infra/ user@server:/path/to/project/

# 2. На сервере отредактируйте .env файл
cd /path/to/project/infra
nano .env

# Укажите ваш образ:
# DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest

# 3. Запустите
docker-compose -f docker-compose.prod.hub.yml up -d
```

Docker автоматически скачает образ с Docker Hub!

### Вариант 3: Использование разных версий

В `.env` можно легко переключаться между версиями:

```env
# Production - стабильная версия
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:v1.0.0

# или

# Development - последняя версия
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:latest

# или

# Staging - конкретный коммит
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:sha-abc1234
```

---

## Обновление образа

Когда вы внесли изменения в код:

```bash
# 1. Пересоберите образ
docker build -f infra/Dockerfile.prod -t YOUR_USERNAME/cafe-reservation:latest .

# 2. Загрузите новую версию
docker push YOUR_USERNAME/cafe-reservation:latest

# 3. На сервере обновите образ
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```

---

## Версионирование образов (Best Practice)

Рекомендуется использовать семантическое версионирование:

```bash
# Сборка с версией
docker build -f infra/Dockerfile.prod \
  -t alexey/cafe-reservation:v1.0.0 \
  -t alexey/cafe-reservation:latest \
  .

# Загрузка обеих версий
docker push alexey/cafe-reservation:v1.0.0
docker push alexey/cafe-reservation:latest
```

В docker-compose можно указать конкретную версию:
```yaml
backend:
  image: alexey/cafe-reservation:v1.0.0  # конкретная версия
  # или
  image: alexey/cafe-reservation:latest  # последняя версия
```

---

## Приватные репозитории

Docker Hub позволяет создавать приватные репозитории (бесплатно 1 приватный):

1. На Docker Hub перейдите в настройки репозитория
2. Измените видимость на "Private"
3. Для доступа нужно будет авторизоваться: `docker login`

---

## Автоматизация через GitHub Actions (опционально)

Создайте файл `.github/workflows/docker-publish.yml`:

```yaml
name: Docker Build and Push

on:
  push:
    branches: [ main, develop ]
    tags: [ 'v*' ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          file: ./infra/Dockerfile.prod
          push: true
          tags: |
            ${{ secrets.DOCKERHUB_USERNAME }}/cafe-reservation:latest
            ${{ secrets.DOCKERHUB_USERNAME }}/cafe-reservation:${{ github.sha }}
```

Не забудьте добавить секреты в настройках GitHub репозитория:
- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (создается в Docker Hub → Account Settings → Security)

---

## Полезные команды

```bash
# Просмотр локальных образов
docker images

# Удаление локального образа
docker rmi YOUR_USERNAME/cafe-reservation:latest

# Скачивание образа без запуска
docker pull YOUR_USERNAME/cafe-reservation:latest

# Просмотр информации об образе
docker inspect YOUR_USERNAME/cafe-reservation:latest

# Просмотр истории слоев образа
docker history YOUR_USERNAME/cafe-reservation:latest
```

---

## Troubleshooting

### Ошибка "denied: requested access to the resource is denied"
- Убедитесь, что вы авторизованы: `docker login`
- Проверьте правильность username в имени образа

### Ошибка "no such file or directory" при сборке
- Проверьте, что вы находитесь в корне проекта
- Проверьте пути в Dockerfile

### Образ слишком большой
- Используйте `.dockerignore` для исключения ненужных файлов
- Рассмотрите multi-stage builds
- Удалите кэш apt после установки пакетов

---

## Резюме

1. **Один образ** = `YOUR_USERNAME/cafe-reservation:latest`
2. **Три сервиса** используют этот образ с разными командами:
   - Backend: `command: ["/app/entrypoint.sh", "backend"]`
   - Celery Worker: `command: ["/app/entrypoint.sh", "celery_worker"]`
   - Flower: `command: ["/app/entrypoint.sh", "flower"]`
3. **Преимущество**: Быстрое развертывание на любом сервере без пересборки

Удачи! 🚀
