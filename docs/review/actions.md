# Ревью эндпоинтов действий (actions.py)

**Файл:** `src/app/api/endpoints/actions.py`

## Обзор

Файл содержит 4 эндпоинта для управления действиями/акциями кафе:
- `GET /` - получение списка действий
- `POST /` - создание действия
- `PATCH /{action_id}` - обновление действия
- `DELETE /{action_id}` - деактивация действия

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

Критических проблем безопасности не обнаружено, но есть важные рекомендации ниже.

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие валидации cafes_id**
**Расположение:** `actions.py:52-82`, `actions.py:85-122`

**Проблема:** Нет проверки, что все указанные cafe_id существуют и активны

**Рекомендация:**
```python
@router.post(
    '/',
    response_model=ActionInfo,
    status_code=status.HTTP_201_CREATED,
    summary='Создание действия',
)
@log_user_action('создание', 'действие')
async def create_action(
    action_in: ActionCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> Action:
    # Валидация cafes_id
    if action_in.cafes_id:
        cafes = await cafes_crud.get_cafes_by_ids(action_in.cafes_id, session)
        if len(cafes) != len(action_in.cafes_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Одно или несколько кафе не найдены",
            )

        # Менеджер может создать действие только для своих кафе
        if user.role == UserRole.MANAGER:
            managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
            if not all(cid in managed_cafe_ids for cid in action_in.cafes_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=Messages.CAFE_ACCESS_DENIED_MSG,
                )

    # Валидация photo_id
    if action_in.photo_id:
        photo = await media_crud.get(action_in.photo_id, session)
        if not photo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.MEDIA_NOT_FOUND_MSG,
            )

    try:
        async with session.begin_nested():
            action = await actions_crud.create(action_in, session)

            if action_in.cafes_id:
                await actions_crud.set_cafes_for_action(
                    action.id,
                    action_in.cafes_id,
                    session
                )

        await session.commit()
        return await actions_crud.get_with_relationships(action.id, session)
    except Exception as e:
        await session.rollback()
        logger.error(f"Error creating action: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при создании действия",
        )
```

### 2. **Отсутствие проверки photo_id**
**Расположение:** `actions.py:52-82`, `actions.py:85-122`

**Проблема:** Нет валидации, что photo_id существует в таблице media

**Рекомендация:** См. код выше

### 3. **Отсутствие валидации дат**
**Расположение:** Схемы `ActionCreate` и `ActionUpdate`

**Проблема:** Нет проверки, что `start_date < end_date` и что даты не в прошлом

**Рекомендация:**
```python
from datetime import date
from pydantic import field_validator, model_validator

class ActionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    start_date: date
    end_date: date
    photo_id: Optional[int] = None
    cafes_id: List[int] = Field(default_factory=list)

    @field_validator('start_date')
    @classmethod
    def validate_start_date(cls, v):
        if v < date.today():
            raise ValueError('Дата начала не может быть в прошлом')
        return v

    @model_validator(mode='after')
    def validate_date_range(self):
        if self.start_date >= self.end_date:
            raise ValueError('Дата начала должна быть меньше даты окончания')

        # Проверить разумную длительность (например, не более 1 года)
        duration = (self.end_date - self.start_date).days
        if duration > 365:
            raise ValueError('Длительность акции не должна превышать 1 год')

        return self
```

### 4. **Отсутствие проверки уникальности photo_id**
**Расположение:** `actions.py:52-82`, `actions.py:85-122`

**Проблема:** Несколько действий могут использовать одну фотографию

**Рекомендация:**
```python
# Если требуется уникальность:
if action_in.photo_id:
    existing_action = await actions_crud.get_by_photo_id(action_in.photo_id, session)
    if existing_action:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Эта фотография уже используется другим действием",
        )
```

### 5. **Отсутствие автоматической деактивации истекших действий**
**Расположение:** `actions.py:20-49`

**Проблема:** Действия с прошедшей `end_date` продолжают показываться

**Рекомендация:**
```python
# В CRUD добавить фильтр по актуальным датам
async def get_active_actions(
    self,
    session: AsyncSession,
    cafe_id: Optional[int] = None
) -> List[Action]:
    from datetime import date

    query = select(self.model).where(
        self.model.is_active.is_(True),
        self.model.start_date <= date.today(),
        self.model.end_date >= date.today()
    )

    if cafe_id:
        query = query.join(cafe_actions).where(cafe_actions.c.cafe_id == cafe_id)

    result = await session.execute(query)
    return result.scalars().all()

# В эндпоинте
@router.get(
    '/',
    response_model=List[ActionInfo],
    status_code=status.HTTP_200_OK,
    summary='Получение списка действий',
)
async def get_actions(
    show_all: bool = Query(False, description='Показать все действия'),
    only_current: bool = Query(True, description='Показать только текущие (не истекшие)'),
    cafe_id: Optional[int] = Query(None, description='Фильтр по кафе'),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Action]:
    if only_current and not show_all:
        return await actions_crud.get_active_actions(session, cafe_id)

    return await actions_crud.get_all_actions(show_all, cafe_id, session)
```

### 6. **Отсутствие фильтрации для менеджеров**
**Расположение:** `actions.py:20-49`

**Проблема:** Менеджер видит все действия, а не только своих кафе

**Рекомендация:**
```python
@router.get(
    '/',
    response_model=List[ActionInfo],
    status_code=status.HTTP_200_OK,
    summary='Получение списка действий',
)
async def get_actions(
    show_all: bool = Query(False, ...),
    cafe_id: Optional[int] = Query(None, ...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Action]:
    # Для менеджера фильтровать по его кафе
    if user.role == UserRole.MANAGER:
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
        if cafe_id and cafe_id not in managed_cafe_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )
        return await actions_crud.get_actions_by_cafe_ids(
            managed_cafe_ids,
            show_all,
            session
        )

    if cafe_id:
        return await actions_crud.get_actions_by_cafe(cafe_id, show_all, session)

    return await actions_crud.get_all_actions(show_all, session)
```

### 7. **Отсутствие проверки прав при деактивации**
**Расположение:** `actions.py:125-151`

**Проблема:** Менеджер может деактивировать действие, не привязанное к его кафе

**Рекомендация:**
```python
@router.delete(
    '/{action_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Деактивация действия',
)
@log_user_action('деактивация', 'действие')
async def deactivate_action_by_id(
    action_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> None:
    action = await actions_crud.get_with_relationships(action_id, session)
    if not action:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.ACTION_NOT_FOUND_MSG,
        )

    # Проверка прав менеджера
    if user.role == UserRole.MANAGER:
        action_cafe_ids = [cafe.id for cafe in action.cafes]
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]

        if not any(cid in managed_cafe_ids for cid in action_cafe_ids):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.ACTION_ACCESS_DENIED_MSG,
            )

    await actions_crud.deactivate(action_id, session)
```

### 8. **Отсутствие пагинации**
**Расположение:** `actions.py:20-49`

**Рекомендация:**
```python
async def get_actions(
    show_all: bool = Query(False, ...),
    only_current: bool = Query(True, ...),
    cafe_id: Optional[int] = Query(None, ...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Action]:
```

### 9. **Статус код при создании**
**Расположение:** `actions.py:55`

**Положительно:** ✅ Правильно используется `HTTP_201_CREATED`

### 10. **Недостаточное логирование**
**Расположение:** Весь файл

**Рекомендация:**
```python
logger = get_logger('actions_endpoints')

logger.info(f"User {user.id} created action {action.id}")
logger.info(f"User {user.id} updated action {action_id}")
logger.info(f"User {user.id} deactivated action {action_id}")
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита
2. ✅ Правильный статус код 201 при создании
3. ✅ Разделение прав доступа по ролям
4. ✅ Поддержка many-to-many связи с кафе
5. ✅ Мягкое удаление через деактивацию
6. ✅ Хорошая документация эндпоинтов
