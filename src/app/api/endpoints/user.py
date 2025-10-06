from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    validate_not_self_deletion,
    validate_user_uniqueness,
)
from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import (
    UserManager,
    admin_or_manager,
    auth_backend,
    current_administrator,
    current_user,
    fastapi_users,
    get_jwt_strategy,
    get_user_manager,
    optional_current_user,
)
from app.crud.user import user_crud
from app.logging import get_logger, log_user_action
from app.models.user import User
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter()
logger = get_logger('user_endpoints')

# Включаем только роутер для логаута и обновления токена
auth_router = fastapi_users.get_auth_router(auth_backend)
# Удаляем роут логина из стандартного роутера
auth_router.routes = [
    route for route in auth_router.routes if not route.path.endswith('/login')
]
router.include_router(
    auth_router,
    prefix=Constants.AUTH_PREFIX,
    tags=Constants.AUTH_TAGS,
)


@router.post(
    '/auth/login',
    tags=Constants.AUTH_TAGS,
    summary='Логин по email или phone',
    description='Аутентификация пользователя по email или phone и паролю.',
)
async def login_by_email_or_phone(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
) -> Dict[str, Any]:
    """Логин пользователя по email или phone."""
    logger.info(f'Попытка входа для пользователя: {form_data.username}')

    user = await user_manager.get_by_email_or_phone(form_data.username)
    if not user:
        logger.warning(
            f'Ошибка входа: пользователь не найден: {form_data.username}',
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=Messages.INVALID_USERNAME_OR_PASSWORD_MSG,
        )

    if not user_manager.password_helper.verify_and_update(
        form_data.password,
        user.hashed_password,
    )[0]:
        logger.warning(
            f'Ошибка входа: неверный пароль для пользователя: '
            f'{form_data.username}',
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=Messages.INVALID_USERNAME_OR_PASSWORD_MSG,
        )

    strategy = get_jwt_strategy()
    access_token = await strategy.write_token(user)

    logger.info(
        f'Успешный вход пользователя: {user.username} (ID: {user.id})',
    )

    return {
        'access_token': access_token,
        'token_type': 'bearer',
    }


@router.get(
    '/users/me',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary='Получить данные текущего пользователя',
    description='Получить данные текущего авторизованного пользователя.',
)
async def get_current_user_data(
    current_user: User = Depends(current_user),
) -> UserRead:
    """Получить данные текущего пользователя."""
    return current_user


@router.patch(
    '/users/me',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary='Обновить данные текущего пользователя',
    description='Обновить данные текущего авторизованного пользователя.',
)
async def update_current_user(
    user_update: UserUpdate,
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
    current_user: User = Depends(current_user),
) -> UserRead:
    """Обновить данные текущего пользователя."""
    try:
        updated_user = await user_crud.update_user(
            current_user.id,
            user_update,
            session,
            user_manager,
        )
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.USER_NOT_FOUND_MSG,
            )
        return updated_user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    '/users',
    response_model=List[UserRead],
    tags=Constants.USERS_TAGS,
    summary=Descriptions.GET_ALL_USERS_SUMMARY,
    description='Получить список всех пользователей. '
    'Доступно администраторам и менеджерам.',
)
async def get_all_users(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
    skip: int = 0,
    limit: int = 100
) -> List[UserRead]:
    """Получить список всех активных пользователей.

    Доступно администраторам и менеджерам.
    """
    return await user_crud.get_multi(session, skip=skip, limit=limit)


@router.post(
    '/users',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    status_code=status.HTTP_201_CREATED,
    summary='Создать пользователя',
    description='Создать нового пользователя. '
    'Для неавторизованных: создает USER. '
    'Для админ/менеджер: создает с любой ролью.',
)
@log_user_action('создание', 'пользователь')
async def create_user(
    user_create: UserCreate,
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
    current: Optional[User] = Depends(optional_current_user),
) -> UserRead:
    """Создать пользователя.

    Логика работы:
    - Если пользователь не авторизован: создает USER (роль 0)
    - Если пользователь админ/менеджер: создает с указанной ролью
    """
    if current is not None:
        if current.role not in [1, 2]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.INSUFFICIENT_PERMISSIONS_CREATE_MSG,
            )
    else:
        user_create.role = 0

    # Проверяем уникальность полей
    try:
        await validate_user_uniqueness(
            user_create.email,
            user_create.username,
            user_create.phone,
            session,
            user_crud
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    return await user_crud.create_user(user_create, session, user_manager)


@router.get(
    '/users/{id}',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary='Получить пользователя по ID',
    description='Получить данные пользователя по ID. '
    'Доступно администраторам и менеджерам.',
)
async def get_user_by_id(
    id: int,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> UserRead:
    """Получить пользователя по ID.

    Доступно администраторам и менеджерам.
    """
    user_obj = await user_crud.get(id, session)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )
    return user_obj


@router.patch(
    '/users/{id}',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary='Обновить пользователя по ID',
    description='Обновить данные пользователя по ID. '
    'Доступно администраторам и менеджерам.',
)
@log_user_action('обновление', 'пользователь')
async def update_user_by_id(
    id: int,
    user_update: UserUpdate,
    session: AsyncSession = Depends(get_async_session),
    user_manager=Depends(get_user_manager),
    current: User = Depends(admin_or_manager),
):
    """Обновить пользователя по ID.

    Доступно администраторам и менеджерам.
    """
    # Получаем текущего пользователя для проверки уникальности
    current_user = await user_crud.get(id, session)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )

    # Проверяем уникальность измененных полей
    update_data = user_update.model_dump(exclude_unset=True)
    email_to_check = update_data.get('email', current_user.email)
    username_to_check = update_data.get('username', current_user.username)
    phone_to_check = update_data.get('phone', current_user.phone)

    try:
        await validate_user_uniqueness(
            email_to_check,
            username_to_check,
            phone_to_check,
            session,
            user_crud,
            exclude_user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    updated_user = await user_crud.update_user(
        id,
        user_update,
        session,
        user_manager,
    )
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )
    return updated_user


@router.delete(
    '/users/{id}',
    status_code=status.HTTP_204_NO_CONTENT,
    tags=Constants.USERS_TAGS,
    summary=Descriptions.DELETE_USER_SUMMARY,
    description='Деактивировать пользователя по ID. '
    'Устанавливает is_active=False. '
    'Доступно только администраторам.',
)
@log_user_action('деактивация', 'пользователь')
async def deactivate_user_by_id(
    id: int,
    session: AsyncSession = Depends(get_async_session),
    admin: User = Depends(current_administrator),
):
    """Деактивировать пользователя по ID.

    Устанавливает is_active=False (мягкое удаление).
    Только для администраторов.
    """
    validate_not_self_deletion(admin.id, id)

    deactivated_user = await user_crud.deactivate(id, session)
    if not deactivated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )

    return
