# Ревью эндпоинтов временных слотов (timeslot.py)

**Файл:** `src/app/api/endpoints/timeslot.py`

## Обзор

Файл содержит 5 эндпоинтов для управления временными слотами:
- `GET /` - получение списка временных слотов
- `POST /` - создание временного слота
- `GET /{slot_id}` - получение слота по ID
- `PATCH /{slot_id}` - обновление слота
- `DELETE /{slot_id}` - деактивация слота

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Отсутствие проверки пересечения временных слотов**
**Расположение:** `timeslot.py:61-91`, `timeslot.py:121-159`

**Проблема:** Можно создать временные слоты, которые пересекаются по времени для одного кафе. Это может привести к конфликтам бронирований

**Исправление:**
```python
# В CRUD добавить метод проверки пересечений
async def check_timeslot_overlap(
    self,
    cafe_id: int,
    start_time: time,
    end_time: time,
    session: AsyncSession,
    exclude_slot_id: Optional[int] = None,
) -> bool:
    """Проверить пересечение временных слотов."""
    query = select(TimeSlot).where(
        TimeSlot.cafe_id == cafe_id,
        TimeSlot.is_active.is_(True),
        or_(
            # Новый слот начинается внутри существующего
            and_(
                TimeSlot.start_time <= start_time,
                TimeSlot.end_time > start_time
            ),
            # Новый слот заканчивается внутри существующего
            and_(
                TimeSlot.start_time < end_time,
                TimeSlot.end_time >= end_time
            ),
            # Новый слот полностью охватывает существующий
            and_(
                TimeSlot.start_time >= start_time,
                TimeSlot.end_time <= end_time
            )
        )
    )

    if exclude_slot_id:
        query = query.where(TimeSlot.id != exclude_slot_id)

    result = await session.execute(query)
    overlapping = result.scalars().first()

    return overlapping is not None

# В эндпоинте создания:
if await timeslot_crud.check_timeslot_overlap(
    slot_in.cafe_id,
    slot_in.start_time,
    slot_in.end_time,
    session
):
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Временной слот пересекается с существующим слотом в этом кафе",
    )
```

### 2. **Race condition при создании слотов**
**Расположение:** `timeslot.py:61-91`

**Проблема:** Между проверкой пересечений и созданием слота может быть создан другой конфликтующий слот

**Исправление:**
```python
# Использовать database constraint для уникальности
# В модели TimeSlot добавить:
__table_args__ = (
    Index('idx_cafe_time', 'cafe_id', 'start_time', 'end_time'),
    # Использовать exclusion constraint в PostgreSQL для проверки пересечений
)

# В коде обернуть создание в try-except
try:
    slot = await timeslot_crud.create(slot_in, session)
    await session.commit()
except IntegrityError:
    await session.rollback()
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Временной слот конфликтует с существующим",
    )
```

### 3. **Отсутствие валидации cafe_id**
**Расположение:** `timeslot.py:61-91`

**Проблема:** Нет проверки, что кафе существует перед созданием временного слота

**Исправление:**
```python
@router.post(
    '/',
    response_model=TimeSlotInfo,
    status_code=status.HTTP_201_CREATED,
    summary='Создание временного слота',
)
@log_user_action('создание', 'временной слот')
async def create_timeslot(
    slot_in: TimeSlotCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> TimeSlot:
    # Проверить существование кафе
    cafe = await cafes_crud.get(slot_in.cafe_id, session)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )

    if not cafe.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невозможно создать слот для неактивного кафе",
        )

    # Проверка прав менеджера
    if user.role == UserRole.MANAGER:
        if not await cafes_crud.check_manager_access(session, user, slot_in.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )

    # Проверить пересечения
    if await timeslot_crud.check_timeslot_overlap(
        slot_in.cafe_id, slot_in.start_time, slot_in.end_time, session
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Временной слот пересекается с существующим",
        )

    slot = await timeslot_crud.create(slot_in, session)
    return slot
```

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие валидации времени в схеме**
**Расположение:** Схемы `TimeSlotCreate` и `TimeSlotUpdate`

**Проблема:** Нет проверки, что `start_time < end_time` и что разница между ними разумная

**Рекомендация:**
```python
from pydantic import field_validator, model_validator

class TimeSlotCreate(BaseModel):
    cafe_id: int
    start_time: time
    end_time: time

    @model_validator(mode='after')
    def validate_time_range(self):
        if self.start_time >= self.end_time:
            raise ValueError('Время начала должно быть меньше времени окончания')

        # Проверить разумную длительность (например, минимум 30 минут, максимум 4 часа)
        from datetime import datetime, timedelta
        start = datetime.combine(datetime.today(), self.start_time)
        end = datetime.combine(datetime.today(), self.end_time)
        duration = (end - start).total_seconds() / 60

        if duration < 30:
            raise ValueError('Длительность слота должна быть не менее 30 минут')
        if duration > 240:
            raise ValueError('Длительность слота должна быть не более 4 часов')

        return self
```

### 2. **Отсутствие проверки активных бронирований при деактивации**
**Расположение:** `timeslot.py:187-216`

**Проблема:** Временной слот можно деактивировать даже если есть активные бронирования

**Рекомендация:**
```python
@router.delete(
    '/{slot_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Деактивация временного слота',
)
@log_user_action('деактивация', 'временной слот')
async def deactivate_timeslot_by_id(
    slot_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> None:
    slot = await timeslot_crud.get(slot_id, session)
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TIMESLOT_NOT_FOUND_MSG,
        )

    # Проверить активные бронирования
    from datetime import date
    active_bookings = await booking_crud.get_active_bookings_for_slot(
        slot_id=slot_id,
        from_date=date.today(),
        session=session
    )

    if active_bookings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Невозможно деактивировать слот: есть {len(active_bookings)} активных бронирований",
        )

    # Проверка прав менеджера
    if user.role == UserRole.MANAGER:
        if not await cafes_crud.check_manager_access(session, user, slot.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.TIMESLOT_ACCESS_DENIED_MSG,
            )

    await timeslot_crud.deactivate(slot_id, session)
```

### 3. **Отсутствие фильтрации по cafe_id для менеджеров**
**Расположение:** `timeslot.py:22-58`

**Проблема:** Менеджер видит все временные слоты, а не только своих кафе

**Рекомендация:**
```python
@router.get(
    '/',
    response_model=List[TimeSlotInfo],
    status_code=status.HTTP_200_OK,
    summary='Получение списка временных слотов',
)
async def get_timeslots(
    show_all: bool = Query(False, description='Показать все слоты'),
    cafe_id: Optional[int] = Query(None, description='Фильтр по ID кафе'),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[TimeSlot]:
    # Для менеджера фильтровать по его кафе
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if cafe_id and cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )
        return await timeslot_crud.get_slots_by_cafe_ids(
            managed_cafe_ids,
            show_all,
            session
        )

    if cafe_id:
        return await timeslot_crud.get_slots_by_cafe(cafe_id, show_all, session)

    return await timeslot_crud.get_all_slots(show_all, session)
```

### 4. **Статус код при создании**
**Расположение:** `timeslot.py:64`

**Проблема:** В коде указан правильный статус 201, но это хорошая практика - отметить положительно

**Положительно:** ✅ Правильно используется `HTTP_201_CREATED`

### 5. **Отсутствие проверки при изменении cafe_id**
**Расположение:** `timeslot.py:121-159`

**Проблема:** При обновлении можно изменить `cafe_id`, что может привести к конфликтам

**Рекомендация:**
```python
if slot_update.cafe_id and slot_update.cafe_id != slot.cafe_id:
    # Не разрешать менять cafe_id если есть бронирования
    bookings = await booking_crud.get_bookings_for_slot(slot_id, session)
    if bookings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невозможно переместить слот в другое кафе: есть существующие бронирования",
        )

    # Проверить доступ к новому кафе для менеджера
    if user.role == UserRole.MANAGER:
        if not await cafes_crud.check_manager_access(session, user, slot_update.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Нет доступа к целевому кафе",
            )
```

### 6. **Отсутствие пагинации**
**Расположение:** `timeslot.py:22-58`

**Рекомендация:**
```python
async def get_timeslots(
    show_all: bool = Query(False, ...),
    cafe_id: Optional[int] = Query(None, ...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[TimeSlot]:
```

### 7. **Недостаточное логирование**
**Расположение:** Весь файл

**Рекомендация:**
```python
logger = get_logger('timeslot_endpoints')

logger.info(f"User {user.id} created timeslot {slot.id} for cafe {slot.cafe_id}")
logger.info(f"User {user.id} updated timeslot {slot_id}")
logger.info(f"User {user.id} deactivated timeslot {slot_id}")
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита
2. ✅ Правильный статус код 201 при создании
3. ✅ Разделение прав доступа по ролям
4. ✅ Проверка существования слота перед операциями
5. ✅ Мягкое удаление через деактивацию
