# Ревью эндпоинтов столов (table.py)

**Файл:** `src/app/api/endpoints/table.py`

## Обзор

Файл содержит 5 эндпоинтов для управления столами в кафе:
- `GET /` - получение списка столов
- `POST /` - создание стола
- `GET /{table_id}` - получение стола по ID
- `PATCH /{table_id}` - обновление стола
- `DELETE /{table_id}` - деактивация стола

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Отсутствие проверки активных бронирований при деактивации**
**Расположение:** `table.py:186-215`

**Проблема:** Стол можно деактивировать даже если у него есть активные бронирования в будущем. Это нарушит целостность данных

**Исправление:**
```python
@router.delete(
    '/{table_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Деактивация стола',
)
@log_user_action('деактивация', 'стол')
async def deactivate_table_by_id(
    table_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> None:
    table = await table_crud.get(table_id, session)
    if not table:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.TABLE_NOT_FOUND_MSG,
        )

    # Проверить активные бронирования
    from datetime import date
    active_bookings = await booking_crud.get_active_bookings_for_table(
        table_id=table_id,
        from_date=date.today(),
        session=session
    )

    if active_bookings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Невозможно деактивировать стол: есть {len(active_bookings)} активных бронирований",
        )

    # Проверка прав менеджера
    if user.role == UserRole.MANAGER:
        if not await cafes_crud.check_manager_access(session, user, table.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.TABLE_ACCESS_DENIED_MSG,
            )

    await table_crud.deactivate(table_id, session)
```

### 2. **Отсутствие валидации cafe_id при создании**
**Расположение:** `table.py:60-90`

**Проблема:** Нет проверки, что кафе существует и активно перед созданием стола

**Исправление:**
```python
@router.post(
    '/',
    response_model=TableInfo,
    status_code=status.HTTP_201_CREATED,
    summary='Создание стола',
)
@log_user_action('создание', 'стол')
async def create_table(
    table_in: TableCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> Table:
    # Проверить существование кафе
    cafe = await cafes_crud.get(table_in.cafe_id, session)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )

    if not cafe.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невозможно создать стол в неактивном кафе",
        )

    # Проверка прав менеджера
    if user.role == UserRole.MANAGER:
        if not await cafes_crud.check_manager_access(session, user, table_in.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )

    table = await table_crud.create(table_in, session)
    return table
```

### 3. **Отсутствие проверки уникальности номера стола в кафе**
**Расположение:** `table.py:60-90`, `table.py:120-160`

**Проблема:** Можно создать несколько столов с одинаковым номером в одном кафе

**Исправление:**
```python
# В схеме Table добавить unique constraint
# В CRUD перед созданием/обновлением:
async def check_table_number_unique(
    cafe_id: int,
    table_number: str,
    session: AsyncSession,
    exclude_table_id: Optional[int] = None
) -> bool:
    query = select(Table).where(
        Table.cafe_id == cafe_id,
        Table.table_number == table_number,
        Table.is_active.is_(True)
    )
    if exclude_table_id:
        query = query.where(Table.id != exclude_table_id)

    result = await session.execute(query)
    existing_table = result.scalars().first()

    return existing_table is None

# В эндпоинте создания:
if not await table_crud.check_table_number_unique(
    table_in.cafe_id,
    table_in.table_number,
    session
):
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Стол с номером {table_in.table_number} уже существует в этом кафе",
    )
```

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие валидации seats**
**Расположение:** `table.py:60-90`

**Проблема:** В схеме `TableCreate` нет валидации, что количество мест положительное и разумное

**Рекомендация:**
```python
# В схеме TableCreate
class TableCreate(BaseModel):
    cafe_id: int
    table_number: str
    seats: int = Field(gt=0, le=50, description="Количество мест (1-50)")
    description: Optional[str] = None
```

### 2. **Отсутствие фильтрации по cafe_id для менеджеров**
**Расположение:** `table.py:22-57`

**Проблема:** Менеджер может получить список всех столов во всех кафе, а не только в своих

**Рекомендация:**
```python
@router.get(
    '/',
    response_model=List[TableInfo],
    status_code=status.HTTP_200_OK,
    summary='Получение списка столов',
)
async def get_tables(
    show_all: bool = Query(False, description='Показать все столы (включая неактивные)'),
    cafe_id: Optional[int] = Query(None, description='Фильтр по ID кафе'),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Table]:
    # Для менеджера фильтровать по его кафе
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if cafe_id and cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )
        # Если cafe_id не указан, вернуть столы из всех управляемых кафе
        return await table_crud.get_tables_by_cafe_ids(
            managed_cafe_ids,
            show_all,
            session
        )

    # Для админа и обычных пользователей
    if cafe_id:
        return await table_crud.get_tables_by_cafe(cafe_id, show_all, session)

    return await table_crud.get_all_tables(show_all, session)
```

### 3. **Статус код при создании**
**Расположение:** `table.py:63`

**Проблема:** Используется `HTTP_200_OK` в аннотации эндпоинта, но должен быть `HTTP_201_CREATED`

**Исправление:**
```python
status_code=status.HTTP_201_CREATED,
```

### 4. **Отсутствие проверки прав при обновлении cafe_id**
**Расположение:** `table.py:120-160`

**Проблема:** При обновлении стола можно изменить `cafe_id`, переместив стол в другое кафе. Менеджер должен иметь доступ к обоим кафе

**Рекомендация:**
```python
if user.role == UserRole.MANAGER:
    # Проверить доступ к текущему кафе
    if not await cafes_crud.check_manager_access(session, user, table.cafe_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.TABLE_ACCESS_DENIED_MSG,
        )

    # Если меняется cafe_id, проверить доступ к новому кафе
    if table_update.cafe_id and table_update.cafe_id != table.cafe_id:
        if not await cafes_crud.check_manager_access(session, user, table_update.cafe_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Нет доступа к целевому кафе",
            )
```

### 5. **Отсутствие пагинации**
**Расположение:** `table.py:22-57`

**Проблема:** При большом количестве столов запрос может быть медленным

**Рекомендация:**
```python
async def get_tables(
    show_all: bool = Query(False, ...),
    cafe_id: Optional[int] = Query(None, ...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Table]:
```

### 6. **Отсутствие проверки при обновлении table_number**
**Расположение:** `table.py:120-160`

**Проблема:** При обновлении номера стола нет проверки уникальности

**Рекомендация:**
```python
if table_update.table_number and table_update.table_number != table.table_number:
    cafe_id_to_check = table_update.cafe_id or table.cafe_id
    if not await table_crud.check_table_number_unique(
        cafe_id_to_check,
        table_update.table_number,
        session,
        exclude_table_id=table_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Стол с номером {table_update.table_number} уже существует в этом кафе",
        )
```

### 7. **Недостаточное логирование**
**Расположение:** Весь файл

**Рекомендация:**
```python
logger = get_logger('table_endpoints')

logger.info(f"User {user.id} created table {table.id} in cafe {table.cafe_id}")
logger.info(f"User {user.id} updated table {table_id}")
logger.info(f"User {user.id} deactivated table {table_id}")
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита
2. ✅ Разделение прав доступа по ролям
3. ✅ Проверка существования стола перед операциями
4. ✅ Мягкое удаление через деактивацию
5. ✅ Хорошая документация эндпоинтов
