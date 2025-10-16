# Ревью эндпоинтов пользователей (user.py)

**Файл:** `src/app/api/endpoints/user.py`

## Обзор

Файл содержит эндпоинты для управления пользователями и аутентификации:
- `POST /auth/login` - вход в систему
- `POST /auth/logout` - выход из системы
- `GET /users/me` - получение данных текущего пользователя
- `PATCH /users/me` - обновление данных текущего пользователя
- `GET /users` - получение списка пользователей
- `POST /users` - создание пользователя
- `GET /users/{id}` - получение пользователя по ID
- `PATCH /users/{id}` - обновление пользователя по ID
- `DELETE /users/{id}` - деактивация пользователя

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Отсутствие rate limiting на login**
**Расположение:** `user.py:54-102`

**Проблема:** Эндпоинт логина уязвим к brute-force атакам. Нет ограничения количества попыток входа

**Исправление:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post('/auth/login', ...)
@limiter.limit("5/minute")  # Максимум 5 попыток в минуту
async def login_by_email_or_phone(...):
    ...
```

### 2. **Логирование чувствительных данных**
**Расположение:** `user.py:67`, `user.py:72`, `user.py:84`

**Проблема:** Логируются имена пользователей при неудачных попытках входа, что может помочь злоумышленникам в перебор

**Исправление:**
```python
# Не логировать username при неудачных попытках
logger.warning(f'Failed login attempt from IP: {request.client.host}')

# Логировать хешированный идентификатор для анализа
import hashlib
user_hash = hashlib.sha256(form_data.username.encode()).hexdigest()[:8]
logger.warning(f'Failed login for user hash: {user_hash}')
```

### 3. **Утечка информации о существовании пользователя**
**Расположение:** `user.py:69-77`

**Проблема:** Разные сообщения об ошибках позволяют злоумышленнику определить, существует ли пользователь

**Исправление:**
```python
# Использовать одинаковое сообщение для всех ошибок аутентификации
user = await user_manager.get_by_email_or_phone(form_data.username)

if not user or not user_manager.password_helper.verify_and_update(
    form_data.password,
    user.hashed_password if user else "dummy_hash",  # Фиктивная проверка
)[0]:
    logger.warning(f'Failed login attempt from IP: {request.client.host}')
    # Добавить искусственную задержку для замедления brute-force
    await asyncio.sleep(random.uniform(0.5, 1.5))
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=Messages.INVALID_USERNAME_OR_PASSWORD_MSG,
    )
```

### 4. **JWT токены без expiration enforcement**
**Расположение:** `user.py:54-102`

**Проблема:** Нет проверки, что токены имеют разумное время жизни. Logout только логирует событие, но не инвалидирует токен

**Рекомендация:**
- Реализовать blacklist для отозванных токенов
- Использовать refresh tokens
- Установить короткое время жизни access token (15-30 минут)

### 5. **Отсутствие проверки is_active при логине**
**Расположение:** `user.py:66-90`

**Проблема:** Деактивированный пользователь может войти в систему

**Исправление:**
```python
user = await user_manager.get_by_email_or_phone(form_data.username)
if not user or not user.is_active:  # Добавить проверку is_active
    logger.warning(f'Login attempt for inactive/non-existent user')
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=Messages.INVALID_USERNAME_OR_PASSWORD_MSG,
    )
```

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Удаление роутов небезопасным способом**
**Расположение:** `user.py:42-46`

```python
auth_router.routes = [
    route
    for route in auth_router.routes
    if not route.path.endswith('/login') and not route.path.endswith('/logout')
]
```

**Проблема:** Манипуляция с routes после создания роутера - хрупкий паттерн. Лучше использовать include_router с exclude

**Рекомендация:**
```python
# Создать кастомный роутер без нежелательных эндпоинтов
# Или использовать dependencies для переопределения поведения
```

### 2. **Недостаточная валидация при создании пользователя**
**Расположение:** `user.py:185-240`

**Проблема:** Неавторизованный пользователь может создавать аккаунты без подтверждения email/phone

**Рекомендация:**
```python
if current is None:
    # Для регистрации требовать подтверждение email или phone
    verification_code = await send_verification_code(user_create.email or user_create.phone)
    # Создать пользователя в неактивном состоянии
    user_create.is_active = False
    # Сохранить код верификации
```

### 3. **Отсутствие логирования изменений роли**
**Расположение:** `user.py:268-304`

**Проблема:** Изменение роли - критическая операция, требующая аудита, но отсутствует детальное логирование

**Рекомендация:**
```python
@log_user_action('обновление', 'пользователь')
async def update_user_by_id(...):
    target_user = await user_crud.get(id, session)

    # Детальное логирование изменения роли
    if user_update.role is not None and target_user.role != user_update.role:
        logger.warning(
            f"ROLE CHANGE: User {current.id} ({current.username}) "
            f"changed role of user {id} ({target_user.username}) "
            f"from {target_user.role} to {user_update.role}"
        )
```

### 4. **Функция update_user вызывается дважды**
**Расположение:** `user.py:147-162`, `user.py:276-304`

**Проблема:** Логика обновления дублируется через функцию `update_user` из `app.api.utils`

**Рекомендация:** Проверить, что функция `update_user` правильно обрабатывает все случаи и не дублирует проверки

### 5. **Отсутствие пагинации для списка пользователей**
**Расположение:** `user.py:165-182`

**Проблема:** При большом количестве пользователей запрос может быть медленным

**Рекомендация:**
```python
async def get_all_users(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> List[UserRead]:
    return await user_crud.get_multi(session, skip=skip, limit=limit)
```

### 6. **Слабая валидация паролей в схемах**
**Расположение:** `user.py` использует схемы из `app.schemas.user`

**Рекомендация:** Усилить требования к паролям:
- Минимум 1 заглавная буква
- Минимум 1 цифра
- Минимум 1 специальный символ
- Проверка на компрометированные пароли (Have I Been Pwned API)

### 7. **Отсутствие проверки managed_cafes**
**Расположение:** `user.py`

**Проблема:** Нет эндпоинта для управления списком кафе, которыми управляет менеджер

**Рекомендация:** Добавить эндпоинты:
```python
@router.post('/users/{id}/managed_cafes/{cafe_id}')
async def assign_manager_to_cafe(...)

@router.delete('/users/{id}/managed_cafes/{cafe_id}')
async def remove_manager_from_cafe(...)
```

### 8. **Обработка is_active при деактивации**
**Расположение:** `user.py:307-334`

**Проблема:** После деактивации пользователь может остаться залогиненным до истечения токена

**Рекомендация:**
```python
async def deactivate_user_by_id(...):
    # Деактивировать пользователя
    deactivated_user = await user_crud.deactivate(id, session)

    # Инвалидировать все токены пользователя
    await token_blacklist.add_user_tokens(id)

    logger.info(f"User {id} deactivated by admin {admin.id}")
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита действий
2. ✅ Разделение логики создания пользователя для разных ролей
3. ✅ Валидация уникальности email, username, phone
4. ✅ Защита от самоудаления администратора
5. ✅ Кастомный эндпоинт логина с поддержкой email или phone
6. ✅ Использование UserManager от fastapi-users для работы с паролями
7. ✅ Правильные HTTP статус-коды (201 для создания, 204 для удаления)
