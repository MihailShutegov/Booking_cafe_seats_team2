# Ревью эндпоинтов медиа (media.py)

**Файл:** `src/app/api/endpoints/media.py`

## Обзор

Файл содержит 3 эндпоинта для управления медиафайлами:
- `POST /` - загрузка медиафайла
- `GET /{media_id}` - получение информации о медиафайле
- `DELETE /{media_id}` - удаление медиафайла

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Отсутствие антивирусной проверки загружаемых файлов**
**Расположение:** `media.py:29-70`

**Проблема:** Загружаемые файлы не проверяются на вирусы, что представляет серьезную угрозу безопасности

**Исправление:**
```python
import clamd  # ClamAV Python библиотека

# В конфигурации
CLAMAV_HOST = os.getenv('CLAMAV_HOST', 'localhost')
CLAMAV_PORT = int(os.getenv('CLAMAV_PORT', 3310))

@router.post(
    '/',
    response_model=MediaInfo,
    status_code=status.HTTP_201_CREATED,
    summary='Загрузка медиафайла',
)
@log_user_action('загрузка', 'медиафайл')
async def upload_media(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> Media:
    # Проверка размера файла
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    file_content = await file.read()

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Размер файла превышает максимально допустимый ({MAX_FILE_SIZE} байт)",
        )

    # Антивирусная проверка
    try:
        cd = clamd.ClamdNetworkSocket(CLAMAV_HOST, CLAMAV_PORT)
        scan_result = cd.instream(io.BytesIO(file_content))

        if scan_result['stream'][0] == 'FOUND':
            logger.warning(f"Virus detected in uploaded file by user {user.id}: {scan_result['stream'][1]}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Обнаружен вирус в загружаемом файле",
            )
    except Exception as e:
        logger.error(f"Antivirus check failed: {e}")
        # Решить: разрешить загрузку или запретить если антивирус недоступен
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис проверки файлов временно недоступен",
        )

    # Валидация типа файла
    allowed_content_types = [
        'image/jpeg',
        'image/png',
        'image/gif',
        'image/webp',
    ]

    if file.content_type not in allowed_content_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неподдерживаемый тип файла. Разрешены: {', '.join(allowed_content_types)}",
        )

    # Валидация расширения файла
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неподдерживаемое расширение файла. Разрешены: {', '.join(allowed_extensions)}",
        )

    # Продолжить загрузку...
    await file.seek(0)  # Вернуться в начало после чтения
    media = await media_crud.create_from_upload(file, user, session)
    return media
```

### 2. **Возможность DoS через большие файлы**
**Расположение:** `media.py:29-70`

**Проблема:** Нет ограничения размера загружаемого файла на уровне приложения

**Исправление:** См. код выше (проверка MAX_FILE_SIZE)

### 3. **Отсутствие валидации content-type**
**Расположение:** `media.py:29-70`

**Проблема:** Не проверяется, что загружаемый файл действительно является изображением

**Исправление:** См. код выше (проверка allowed_content_types)

### 4. **Недостаточная проверка расширения файла**
**Расположение:** `media.py:29-70`

**Проблема:** Пользователь может загрузить файл с опасным расширением (.php, .exe и т.д.)

**Исправление:** См. код выше (проверка allowed_extensions)

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие rate limiting на upload**
**Расположение:** `media.py:29-70`

**Проблема:** Пользователь может загружать неограниченное количество файлов

**Рекомендация:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post('/', ...)
@limiter.limit("10/hour")  # Максимум 10 загрузок в час
async def upload_media(...):
    ...
```

### 2. **Отсутствие проверки EXIF данных**
**Расположение:** `media.py:29-70`

**Проблема:** Изображения могут содержать EXIF данные с геолокацией и другой чувствительной информацией

**Рекомендация:**
```python
from PIL import Image
import io

async def strip_exif(file_content: bytes) -> bytes:
    """Удалить EXIF данные из изображения."""
    try:
        image = Image.open(io.BytesIO(file_content))

        # Создать новое изображение без EXIF
        data = list(image.getdata())
        image_without_exif = Image.new(image.mode, image.size)
        image_without_exif.putdata(data)

        # Сохранить в bytes
        output = io.BytesIO()
        image_without_exif.save(output, format=image.format)
        return output.getvalue()
    except Exception as e:
        logger.error(f"Error stripping EXIF: {e}")
        return file_content

# В эндпоинте после проверки на вирусы:
file_content = await strip_exif(file_content)
```

### 3. **Отсутствие проверки реального типа файла**
**Расположение:** `media.py:29-70`

**Проблема:** Пользователь может переименовать .exe в .jpg и обойти проверку расширения

**Рекомендация:**
```python
import magic  # python-magic библиотека

def validate_file_type(file_content: bytes, expected_types: list) -> bool:
    """Проверить реальный тип файла по его содержимому."""
    mime = magic.from_buffer(file_content, mime=True)
    return mime in expected_types

# В эндпоинте:
if not validate_file_type(file_content, allowed_content_types):
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Содержимое файла не соответствует заявленному типу",
    )
```

### 4. **Отсутствие оптимизации изображений**
**Расположение:** `media.py:29-70`

**Проблема:** Большие изображения занимают много места и медленно загружаются

**Рекомендация:**
```python
from PIL import Image
import io

async def optimize_image(
    file_content: bytes,
    max_width: int = 1920,
    max_height: int = 1080,
    quality: int = 85
) -> bytes:
    """Оптимизировать изображение."""
    try:
        image = Image.open(io.BytesIO(file_content))

        # Изменить размер если слишком большое
        if image.width > max_width or image.height > max_height:
            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

        # Сохранить с оптимизацией
        output = io.BytesIO()
        image.save(output, format=image.format, optimize=True, quality=quality)
        return output.getvalue()
    except Exception as e:
        logger.error(f"Error optimizing image: {e}")
        return file_content

# В эндпоинте:
file_content = await optimize_image(file_content)
```

### 5. **Отсутствие проверки использования перед удалением**
**Расположение:** `media.py:95-120`

**Проблема:** Медиафайл можно удалить даже если он используется в кафе, блюдах или действиях

**Рекомендация:**
```python
@router.delete(
    '/{media_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удаление медиафайла',
)
@log_user_action('удаление', 'медиафайл')
async def delete_media(
    media_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> None:
    media = await media_crud.get(media_id, session)
    if not media:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.MEDIA_NOT_FOUND_MSG,
        )

    # Проверить использование в других сущностях
    is_used = await media_crud.check_media_usage(media_id, session)
    if is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невозможно удалить медиафайл: он используется в кафе, блюдах или действиях",
        )

    # Проверка прав (если медиа создано другим пользователем)
    if user.role == UserRole.MANAGER and media.uploaded_by != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.MEDIA_ACCESS_DENIED_MSG,
        )

    # Удалить файл из файловой системы
    await media_crud.delete_file(media.file_path)

    # Удалить запись из БД
    await media_crud.delete(media_id, session)
```

### 6. **Отсутствие генерации thumbnails**
**Расположение:** `media.py:29-70`

**Проблема:** Нет миниатюр для предварительного просмотра

**Рекомендация:**
```python
async def create_thumbnail(
    file_content: bytes,
    size: tuple = (300, 300)
) -> bytes:
    """Создать миниатюру изображения."""
    try:
        image = Image.open(io.BytesIO(file_content))
        image.thumbnail(size, Image.Resampling.LANCZOS)

        output = io.BytesIO()
        image.save(output, format=image.format, quality=85)
        return output.getvalue()
    except Exception as e:
        logger.error(f"Error creating thumbnail: {e}")
        return None

# В эндпоинте после сохранения основного файла:
thumbnail_content = await create_thumbnail(file_content)
if thumbnail_content:
    await media_crud.save_thumbnail(media.id, thumbnail_content, session)
```

### 7. **Отсутствие пагинации для списка медиа**
**Расположение:** `media.py` (если есть эндпоинт получения списка)

**Рекомендация:** Добавить пагинацию если такой эндпоинт существует

### 8. **Статус код при создании**
**Расположение:** `media.py:32`

**Положительно:** ✅ Правильно используется `HTTP_201_CREATED`

### 9. **Отсутствие логирования размера файла**
**Расположение:** `media.py:29-70`

**Рекомендация:**
```python
logger = get_logger('media_endpoints')

file_size_mb = len(file_content) / (1024 * 1024)
logger.info(
    f"User {user.id} uploaded media {media.id}: "
    f"{file.filename} ({file_size_mb:.2f} MB, {file.content_type})"
)
```

### 10. **Отсутствие поддержки CDN**
**Расположение:** `media.py:73-92`

**Проблема:** Файлы отдаются напрямую через приложение, что неэффективно

**Рекомендация:**
```python
# Сохранять файлы в S3/MinIO и отдавать URL
@router.get(
    '/{media_id}',
    response_model=MediaInfo,
    status_code=status.HTTP_200_OK,
    summary='Получение информации о медиафайле',
)
async def get_media(
    media_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> Media:
    media = await media_crud.get(media_id, session)
    if not media:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.MEDIA_NOT_FOUND_MSG,
        )

    # Генерировать signed URL для доступа к файлу
    media.url = await media_crud.generate_signed_url(media.file_path)
    media.thumbnail_url = await media_crud.generate_signed_url(media.thumbnail_path)

    return media
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита
2. ✅ Правильный статус код 201 при создании
3. ✅ Использование `UploadFile` от FastAPI
4. ✅ Проверка существования медиафайла перед операциями
5. ✅ Разделение прав доступа по ролям
