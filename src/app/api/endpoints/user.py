import asyncio
import random
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    validate_not_self_deletion,
    validate_user_uniqueness,
)
from app.api.utils import update_user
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
from app.models.user import User, UserRole
from app.schemas.user import (
    UserCreateByAdmin,
    UserRead,
    UserUpdate,
    UserUpdateRole,
)

router = APIRouter()
logger = get_logger('user_endpoints')

# Включаем стандартный auth_router, но удаляем login и logout
# (будем использовать свои кастомные эндпоинты)
auth_router = fastapi_users.get_auth_router(auth_backend)
# Удаляем роуты login и logout из стандартного роутера
auth_router.routes = [
    route
    for route in auth_router.routes
    if not route.path.endswith('/login') and not route.path.endswith('/logout')
]
router.include_router(
    auth_router,
    prefix=Constants.AUTH_PREFIX,
    tags=Constants.AUTH_TAGS,
)


@router.post(
    '/auth/login',
    tags=Constants.AUTH_TAGS,
    summary=Descriptions.LOGIN_SUMMARY,
    description=Descriptions.LOGIN_DESCRIPTION,
)
async def login_by_email_or_phone(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
) -> Dict[str, Any]:
    """Логин пользователя по email или phone."""
    logger.info(f'Попытка входа с IP: {request.client.host}')

    user = await user_manager.get_by_email_or_phone(form_data.username)

    # Проверяем пароль для существующего активного пользователя
    # или фиктивно для несуществующего
    password_valid = False
    if user and user.is_active:
        password_valid = user_manager.password_helper.verify_and_update(
            form_data.password,
            user.hashed_password,
        )[0]

    if not user or not user.is_active or not password_valid:
        logger.warning(
            f'Ошибка входа с IP: {request.client.host}',
        )
        # Добавляем искусственную задержку для замедления brute-force
        await asyncio.sleep(random.uniform(0.5, 1.5))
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


@router.post(
    '/auth/logout',
    tags=Constants.AUTH_TAGS,
    summary=Descriptions.LOGOUT_SUMMARY,
    description=Descriptions.LOGOUT_DESCRIPTION,
)
async def logout(
    user: User = Depends(current_user),
) -> Dict[str, str]:
    """Выход из системы.

    Логирует событие выхода пользователя.
    JWT токены stateless, поэтому реальная инвалидация токена
    происходит на клиенте (удаление токена из хранилища).
    """
    logger.info(
        f'Выход пользователя из системы: {user.username} (ID: {user.id})',
    )
    return {'message': Messages.LOGOUT_SUCCESS_MSG}


@router.get(
    '/users/me',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary=Descriptions.GET_CURRENT_USER_SUMMARY,
    description=Descriptions.GET_CURRENT_USER_DESCRIPTION,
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
    summary=Descriptions.UPDATE_CURRENT_USER_SUMMARY,
    description=Descriptions.UPDATE_CURRENT_USER_DESCRIPTION,
)
async def update_current_user(
    user_update: UserUpdate,
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
    current: User = Depends(current_user),
) -> UserRead:
    """Обновить данные текущего пользователя."""
    updated_user = await update_user(
        current.id,
        user_update,
        session,
        user_manager,
        current,  # пользователь, которого обновляем (сам себя)
        current,  # кто выполняет обновление (тот же пользователь)
    )
    return updated_user


@router.get(
    '/users',
    response_model=List[UserRead],
    tags=Constants.USERS_TAGS,
    summary=Descriptions.GET_ALL_USERS_SUMMARY,
    description=Descriptions.GET_ALL_USERS_DESCRIPTION,
)
async def get_all_users(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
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
    summary=Descriptions.CREATE_USER_SUMMARY,
    description=Descriptions.CREATE_USER_DESCRIPTION,
)
@log_user_action('создание', 'пользователь')
async def create_user(
    user_create: UserCreateByAdmin,
    session: AsyncSession = Depends(get_async_session),
    user_manager: UserManager = Depends(get_user_manager),
    current: Optional[User] = Depends(optional_current_user),
) -> UserRead:
    """Создать пользователя.

    Логика работы в зависимости от роли вызывающего:
    - Неавторизованный пользователь: создается USER,
      поле role игнорируется
    - Менеджер или Администратор: может назначить любую роль
      (USER, MANAGER, ADMIN)
    - Обычный пользователь: доступ запрещен
    """
    # Проверяем права доступа и назначаем роль
    if current is None:
        # Неавторизованный пользователь - регистрация
        # Принудительно устанавливаем роль USER
        user_create.role = UserRole.USER
    elif current.role in [UserRole.MANAGER, UserRole.ADMIN]:
        # Менеджер или администратор - может указать любую роль
        # Роль берется из user_create.role (по умолчанию USER)
        pass
    else:
        # Обычный пользователь не может создавать других
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.INSUFFICIENT_PERMISSIONS_CREATE_MSG,
        )

    # Проверяем уникальность полей
    try:
        await validate_user_uniqueness(
            user_create.email,
            user_create.username,
            user_create.phone,
            session,
            user_crud,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )

    return await user_crud.create_user(user_create, session, user_manager)


@router.get(
    '/users/{id}',
    response_model=UserRead,
    tags=Constants.USERS_TAGS,
    summary=Descriptions.GET_USER_BY_ID_SUMMARY,
    description=Descriptions.GET_USER_BY_ID_DESCRIPTION,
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
    summary=Descriptions.UPDATE_USER_BY_ID_SUMMARY,
    description=Descriptions.UPDATE_USER_BY_ID_DESCRIPTION,
)
@log_user_action('обновление', 'пользователь')
async def update_user_by_id(
    id: int,
    user_update: UserUpdateRole,
    session: AsyncSession = Depends(get_async_session),
    user_manager=Depends(get_user_manager),
    current: User = Depends(admin_or_manager),
) -> UserRead:
    """Обновить пользователя по ID.

    Доступно администраторам и менеджерам.
    Администраторы могут дополнительно изменять роль пользователя.
    """
    # Получаем пользователя для обновления
    target_user = await user_crud.get(id, session)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )

    # Детальное логирование изменения роли
    if user_update.role is not None and target_user.role != user_update.role:
        logger.warning(
            f'ROLE CHANGE: User {current.id} ({current.username}) '
            f'changed role of user {id} ({target_user.username}) '
            f'from {target_user.role} to {user_update.role}'
        )

    updated_user = await update_user(
        id,
        user_update,
        session,
        user_manager,
        target_user,  # пользователь, которого обновляем
        current,  # кто выполняет обновление (админ/менеджер)
    )
    return updated_user


@router.delete(
    '/users/{id}',
    status_code=status.HTTP_204_NO_CONTENT,
    tags=Constants.USERS_TAGS,
    summary=Descriptions.DELETE_USER_SUMMARY,
    description=Descriptions.DELETE_USER_DESCRIPTION,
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
