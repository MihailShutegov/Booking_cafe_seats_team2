# Ревью эндпоинтов блюд (dish.py)

**Файл:** `src/app/api/endpoints/dish.py`

## Обзор

Файл содержит 5 эндпоинтов для управления блюдами:
- `GET /` - получение списка блюд
- `POST /` - создание блюда
- `GET /{dish_id}` - получение блюда по ID
- `PATCH /{dish_id}` - обновление блюда
- `DELETE /{dish_id}` - деактивация блюда

---

## КРИТИЧЕСКИЕ ИСПРАВЛЕНИЯ

### 1. **Потенциальный SQL injection риск**
**Расположение:** `dish_crud.py` (используется в эндпоинтах)

**Проблема:** При работе с many-to-many таблицей `cafe_dishes` может использоваться raw SQL или небезопасная конкатенация

**Исправление:**
```python
# Проверить в dish_crud.py, что используется параметризованный запрос
# Правильно:
from sqlalchemy import insert, delete

async def add_cafe_to_dish(
    self,
    dish_id: int,
    cafe_id: int,
    session: AsyncSession
) -> None:
    stmt = insert(cafe_dishes).values(dish_id=dish_id, cafe_id=cafe_id)
    await session.execute(stmt)
    await session.commit()

# Неправильно (если такое есть - исправить):
# query = f"INSERT INTO cafe_dishes VALUES ({dish_id}, {cafe_id})"
```

### 2. **Отсутствие транзакций при работе с cafe_dishes**
**Расположение:** `dish.py:61-94`, `dish.py:124-163`

**Проблема:** При создании/обновлении блюда операции с основной таблицей и many-to-many таблицей не находятся в одной транзакции

**Исправление:**
```python
@router.post(
    '/',
    response_model=DishInfo,
    status_code=status.HTTP_201_CREATED,
    summary='Создание блюда',
)
@log_user_action('создание', 'блюдо')
async def create_dish(
    dish_in: DishCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> Dish:
    # Валидация cafes_id
    if dish_in.cafes_id:
        cafes = await cafes_crud.get_cafes_by_ids(dish_in.cafes_id, session)
        if len(cafes) != len(dish_in.cafes_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Одно или несколько кафе не найдены",
            )

        # Менеджер может создать блюдо только для своих кафе
        if user.role == UserRole.MANAGER:
            managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]
            if not all(cid in managed_cafe_ids for cid in dish_in.cafes_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=Messages.CAFE_ACCESS_DENIED_MSG,
                )

    # Валидация photo_id
    if dish_in.photo_id:
        photo = await media_crud.get(dish_in.photo_id, session)
        if not photo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.MEDIA_NOT_FOUND_MSG,
            )

    try:
        # Начать транзакцию явно
        async with session.begin_nested():
            dish = await dish_crud.create(dish_in, session)

            # Добавить связи с кафе
            if dish_in.cafes_id:
                await dish_crud.set_cafes_for_dish(
                    dish.id,
                    dish_in.cafes_id,
                    session
                )

        await session.commit()

        # Загрузить полную информацию
        return await dish_crud.get_with_relationships(dish.id, session)
    except Exception as e:
        await session.rollback()
        logger.error(f"Error creating dish: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при создании блюда",
        )
```

### 3. **Отсутствие проверки существования photo_id**
**Расположение:** `dish.py:61-94`, `dish.py:124-163`

**Проблема:** Нет валидации, что указанный photo_id существует в таблице media

**Исправление:** См. код выше в исправлении #2

---

## РЕКОМЕНДУЕМЫЕ УЛУЧШЕНИЯ

### 1. **Отсутствие валидации cafes_id**
**Расположение:** `dish.py:61-94`, `dish.py:124-163`

**Проблема:** Нет проверки, что все указанные cafe_id существуют

**Рекомендация:** См. код в исправлении #2

### 2. **Отсутствие проверки уникальности photo_id**
**Расположение:** `dish.py:61-94`, `dish.py:124-163`

**Проблема:** Несколько блюд могут использовать одну и ту же фотографию, что может быть нежелательно

**Рекомендация:**
```python
# Если требуется уникальность фото для каждого блюда:
if dish_in.photo_id:
    existing_dish = await dish_crud.get_by_photo_id(dish_in.photo_id, session)
    if existing_dish:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Эта фотография уже используется другим блюдом",
        )
```

### 3. **Отсутствие валидации price**
**Расположение:** Схема `DishCreate`

**Проблема:** Нет проверки, что цена положительная и разумная

**Рекомендация:**
```python
from decimal import Decimal

class DishCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Decimal = Field(gt=0, le=999999, decimal_places=2)
    category: str = Field(min_length=1, max_length=50)
    photo_id: Optional[int] = None
    cafes_id: List[int] = Field(default_factory=list)

    @field_validator('price')
    @classmethod
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Цена должна быть положительной')
        if v > 999999:
            raise ValueError('Цена слишком большая')
        return v
```

### 4. **Неэффективная загрузка данных**
**Расположение:** `dish.py:22-59`, `dish.py:97-121`

**Проблема:** Может делаться N+1 запрос при загрузке связанных кафе

**Рекомендация:**
```python
# В CRUD использовать joinedload
from sqlalchemy.orm import joinedload

async def get_all_dishes(
    self,
    show_all: bool,
    session: AsyncSession
) -> List[Dish]:
    query = select(self.model).options(
        joinedload(self.model.cafes),
        joinedload(self.model.photo)
    )

    if not show_all:
        query = query.where(self.model.is_active.is_(True))

    result = await session.execute(query)
    return result.unique().scalars().all()
```

### 5. **Отсутствие фильтрации по категории**
**Расположение:** `dish.py:22-59`

**Проблема:** Нет возможности фильтровать блюда по категории

**Рекомендация:**
```python
@router.get(
    '/',
    response_model=List[DishInfo],
    status_code=status.HTTP_200_OK,
    summary='Получение списка блюд',
)
async def get_dishes(
    show_all: bool = Query(False, description='Показать все блюда'),
    category: Optional[str] = Query(None, description='Фильтр по категории'),
    cafe_id: Optional[int] = Query(None, description='Фильтр по кафе'),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Dish]:
    if category or cafe_id:
        return await dish_crud.get_dishes_filtered(
            show_all=show_all,
            category=category,
            cafe_id=cafe_id,
            session=session
        )

    return await dish_crud.get_all_dishes(show_all, session)
```

### 6. **Отсутствие проверки прав менеджера при деактивации**
**Расположение:** `dish.py:190-217`

**Проблема:** Менеджер может деактивировать блюдо, даже если оно не привязано к его кафе

**Рекомендация:**
```python
@router.delete(
    '/{dish_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Деактивация блюда',
)
@log_user_action('деактивация', 'блюдо')
async def deactivate_dish_by_id(
    dish_id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> None:
    dish = await dish_crud.get_with_relationships(dish_id, session)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.DISH_NOT_FOUND_MSG,
        )

    # Менеджер может удалить блюдо только если оно привязано к его кафе
    if user.role == UserRole.MANAGER:
        dish_cafe_ids = [cafe.id for cafe in dish.cafes]
        managed_cafe_ids = [cafe.id for cafe in user.managed_cafes]

        # Проверить, что хотя бы одно кафе блюда управляется менеджером
        if not any(cid in managed_cafe_ids for cid in dish_cafe_ids):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.DISH_ACCESS_DENIED_MSG,
            )

    await dish_crud.deactivate(dish_id, session)
```

### 7. **Отсутствие пагинации**
**Расположение:** `dish.py:22-59`

**Рекомендация:**
```python
async def get_dishes(
    show_all: bool = Query(False, ...),
    category: Optional[str] = Query(None, ...),
    cafe_id: Optional[int] = Query(None, ...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> List[Dish]:
```

### 8. **Статус код при создании**
**Расположение:** `dish.py:64`

**Положительно:** ✅ Правильно используется `HTTP_201_CREATED`

### 9. **Недостаточное логирование**
**Расположение:** Весь файл

**Рекомендация:**
```python
logger = get_logger('dish_endpoints')

logger.info(f"User {user.id} created dish {dish.id}")
logger.info(f"User {user.id} updated dish {dish_id}")
logger.info(f"User {user.id} deactivated dish {dish_id}")
```

---

## Положительные моменты

1. ✅ Использование декоратора `@log_user_action` для аудита
2. ✅ Правильный статус код 201 при создании
3. ✅ Разделение прав доступа по ролям
4. ✅ Поддержка many-to-many связи с кафе
5. ✅ Мягкое удаление через деактивацию
6. ✅ Проверка существования блюда перед операциями
