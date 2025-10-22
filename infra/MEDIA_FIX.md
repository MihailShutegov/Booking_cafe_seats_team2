# Исправление ошибки 403 Forbidden для медиа файлов

## Проблема
При попытке доступа к медиа файлам через Nginx возникает ошибка:
```
403 Forbidden
nginx/1.29.2
```

## Причины
1. **Конфликт конфигураций**: Стандартный `/etc/nginx/conf.d/default.conf` перехватывает запросы до вашего кастомного nginx.conf
2. **Права доступа**: Nginx не имеет прав доступа к директории `/usr/share/nginx/html/media/`

## Решение

### Шаг 1: Пересобрать образ с исправлениями

Были внесены изменения:
- `infra/Dockerfile.prod` - добавлены права 755 на директории media и logs
- `infra/entrypoint.sh` - добавлена установка прав при старте контейнера
- `infra/nginx.conf` - добавлены логи для отладки и autoindex

```bash
# Пересоберите образ
docker build -f infra/Dockerfile.prod -t alexeyfilichkin/cafe-reservation:v1.0.2 .

# Загрузите на Docker Hub
docker push alexeyfilichkin/cafe-reservation:v1.0.2
```

### Шаг 2: Обновить .env

```env
DOCKER_IMAGE=alexeyfilichkin/cafe-reservation:v1.0.2
```

### Шаг 3: Перезапустить контейнеры

**ВАЖНО**: В docker-compose добавлена команда удаления default.conf:
```yaml
nginx:
  command: >
    sh -c "rm -f /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"
```

Перезапустите:
```bash
cd infra

# Перезапустить только nginx (если только nginx был изменен)
docker-compose -f docker-compose.prod.hub.yml up -d nginx

# Или полный перезапуск всех сервисов
docker-compose -f docker-compose.prod.hub.yml down
docker-compose -f docker-compose.prod.hub.yml up -d
```

### Шаг 4: Проверить права доступа

```bash
# Проверьте права в контейнере backend
docker-compose -f docker-compose.prod.hub.yml exec backend ls -la /app/src/media

# Проверьте права в контейнере nginx
docker-compose -f docker-compose.prod.hub.yml exec nginx ls -la /usr/share/nginx/html/media
```

Должны быть права `drwxr-xr-x` (755).

### Шаг 5: Проверить логи Nginx

```bash
# Смотрим ошибки медиа
docker-compose -f docker-compose.prod.hub.yml exec nginx cat /var/log/nginx/media_error.log

# Смотрим доступ к медиа
docker-compose -f docker-compose.prod.hub.yml exec nginx cat /var/log/nginx/media_access.log
```

## Тестирование

1. Загрузите файл через API
2. Откройте в браузере: `http://your-server/media/`
   - Должен показаться список файлов (autoindex включен)
3. Откройте конкретный файл: `http://your-server/media/filename.jpg`

## Дополнительное решение (если проблема осталась)

Если после всех шагов проблема остается, выполните:

```bash
# Зайдите в контейнер backend
docker-compose -f docker-compose.prod.hub.yml exec backend bash

# Установите права вручную
chmod -R 755 /app/src/media
chown -R root:root /app/src/media

# Выйдите
exit

# Перезапустите nginx
docker-compose -f docker-compose.prod.hub.yml restart nginx
```

## Для Production

После исправления проблемы, закомментируйте autoindex в `nginx.conf`:

```nginx
location /media/ {
    alias /usr/share/nginx/html/media/;

    # autoindex on;  # ЗАКОММЕНТИРОВАТЬ В PRODUCTION

    sendfile on;
    tcp_nopush on;
    expires 30d;
    add_header Cache-Control "public, immutable";

    # Отключить логи в production для производительности
    # access_log off;
}
```

## Проверка работоспособности

```bash
# Загрузите тестовый файл
curl -X POST http://your-server/api/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.jpg"

# Проверьте доступность
curl -I http://your-server/media/test.jpg

# Должен вернуть:
# HTTP/1.1 200 OK
```
