# Ревью эндпоинтов бронирования (booking.py)

**Файл:** `src/app/api/endpoints/booking.py`

## Обзор

Файл содержит 4 эндпоинта для управления бронированиями:
- `GET /` - получение списка бронирований
- `POST /` - создание бронирования
- `GET /{booking_id}` - получение бронирования по ID
- `PATCH /{booking_id}` - обновление бронирования

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Race condition при проверке пересечений**
**Расположение:** `booking.py:193-210`

**Проблема:** Между проверкой `check_user_booking_overlap` и обновлением бронирования может произойти создание конфликтующего бронирования другим запросом

**Исправление:**
```python
# Использовать SELECT FOR UPDATE в CRUD
async def check_user_booking_overlap(
    self,
    user_id: int,
    booking_date: date,
    slot_ids: List[int],
    session: AsyncSession,
    exclude_booking_id: Optional[int] = None,
) -> bool:
    query = (
        select(Booking)
        .where(Booking.user_id == user_id, Booking.booking_date == booking_date)
        .with_for_update()  # Блокировка для предотвращения race condition
    )
    # ... остальная логика
```

### 2. **Потенциальная ошибка с awaitable_attrs**
**Расположение:** `booking.py:196`

```python
current_slots = await booking.awaitable_attrs.time_slots
```

**Проблема:** `awaitable_attrs` - это паттерн SQLAlchemy 2.0 для ленивой загрузки, но здесь не используется правильный подход для получения связанных объектов

**Исправление:**
```python
# Загрузить бронирование с relationships
booking = await booking_crud.get_with_relationships(booking_id, session)
current_slots = booking.time_slots  # Уже загружены
new_slots = booking_in.slot_ids or [slot.id for slot in current_slots]
```

### 3. **Неполная проверка бизнес-логики**
**Расположение:** `booking.py:183-190`

**Проблема:** Проверяется только статус `CANCELED` и `ACTIVE`, но не проверяется `COMPLETED`

**Исправление:**
```python
if (
    booking.booking_date < date.today()
    or booking.status in [BookingStatus.CANCELED, BookingStatus.ACTIVE, BookingStatus.COMPLETED]
):
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=Messages.CANNOT_MODIFY_PAST_BOOKING_MSG,
    )
```

### 4. **Недостаточная проверка прав доступа**
**Расположение:** `booking.py:44`

**Проблема:** Обычный пользователь может видеть только свои бронирования, но фильтр `user_id` устанавливается явно. Если в CRUD есть ошибка, это может привести к утечке данных

**Исправление:** Добавить дополнительную проверку:
```python
if user.role == UserRole.USER:
    if user_id and user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )
    filters['user_id'] = user.id
```

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие валидации cafe_id в параметрах**
**Расположение:** `booking.py:24-71`

**Проблема:** Менеджер может запросить бронирования с `cafe_id`, к которому у него нет доступа, но ошибка 403. Лучше сначала проверить существование кафе

**Рекомендация:**
```python
if cafe_id:
    cafe = await cafes_crud.get(session, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )
```

### 2. **Избыточный запрос после создания**
**Расположение:** `booking.py:99-110`

**Проблема:** После создания делается дополнительный запрос для загрузки деталей. Можно оптимизировать, загружая relationships сразу

**Рекомендация:**
```python
# В CRUD при создании использовать joinedload
booking = await booking_crud.create_booking_with_details(
    obj_in=booking_in,
    user=user,
    session=session,
)
return booking
```

### 3. **Дублирование кода проверки прав**
**Расположение:** `booking.py:132-143`, `booking.py:168-179`

**Проблема:** Логика проверки прав доступа дублируется в методах `get_booking_by_id` и `update_booking_by_id`

**Рекомендация:** Вынести в отдельную функцию-валидатор:
```python
async def check_booking_access(
    booking: Booking,
    user: User
) -> None:
    """Проверка прав доступа к бронированию."""
    if user.role == UserRole.USER and booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.BOOKING_ACCESS_DENIED_MSG,
        )
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if booking.cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.BOOKING_ACCESS_DENIED_MSG,
            )
```

### 4. **Отсутствие проверки существования cafe_id при обновлении**
**Расположение:** `booking.py:153-228`

**Проблема:** При обновлении `booking_in.cafe_id` нет проверки, что новое кафе существует

**Рекомендация:**
```python
if booking_in.cafe_id and booking_in.cafe_id != booking.cafe_id:
    cafe = await cafes_crud.get(session, booking_in.cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )
```

### 5. **Неясная бизнес-логика с table_ids**
**Расположение:** `booking.py:193-210`

**Проблема:** При обновлении проверяется пересечение по слотам, но не проверяется доступность столов

**Рекомендация:** Добавить проверку:
```python
if booking_in.table_ids:
    # Проверить, что столы существуют и принадлежат правильному кафе
    tables = await table_crud.get_tables_by_ids(booking_in.table_ids, session)
    if not all(t.cafe_id == (booking_in.cafe_id or booking.cafe_id) for t in tables):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Столы должны принадлежать указанному кафе",
        )
```

### 6. **Отсутствие валидации guest_number**
**Расположение:** `booking.py:80-110`

**Проблема:** Не проверяется, что `guest_number` не превышает вместимость выбранных столов

**Рекомендация:**
```python
# В CRUD или эндпоинте
total_seats = sum(table.seats for table in selected_tables)
if booking_in.guest_number > total_seats:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Количество гостей ({booking_in.guest_number}) превышает вместимость столов ({total_seats})",
    )
```

### 7. **Отсутствие пагинации для списка бронирований**
**Расположение:** `booking.py:18-71`

**Проблема:** Запрос может вернуть слишком много бронирований

**Рекомендация:**
```python
async def get_all_bookings(
    show_all: bool = Query(False, ...),
    cafe_id: int | None = Query(None, ...),
    user_id: int | None = Query(None, ...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[BookingInfo]:
```

### 8. **Недостаточное логирование**
**Расположение:** Весь файл

**Рекомендация:**
```python
logger = get_logger('booking_endpoints')

logger.info(f"User {user.id} created booking: {booking.id}")
logger.info(f"User {user.id} updated booking: {booking_id}")
logger.warning(f"User {user.id} attempted to access booking {booking_id} without permission")
```

---

## Положительные моменты

1. ✅ Тщательная проверка прав доступа по ролям
2. ✅ Проверка пересечений бронирований
3. ✅ Валидация бизнес-логики (нельзя изменять прошедшие бронирования)
4. ✅ Использование правильных HTTP статус-кодов
5. ✅ Загрузка полных деталей бронирования с relationships
6. ✅ Фильтрация по cafe_id и user_id для менеджеров и админов
