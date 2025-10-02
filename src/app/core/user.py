import logging
from typing import Optional, Union

from fastapi import Depends, HTTPException, Request
from fastapi_users import (
    BaseUserManager,
    FastAPIUsers,
    IntegerIDMixin,
    InvalidPasswordException
)
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy
)
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.constants import Constants, Messages
from app.core.db import get_async_session
from app.models.user import User, UserRole
from app.schemas.user import UserCreate
from app.schemas.validators import validate_password


async def get_user_db(
        session: AsyncSession = Depends(get_async_session)
):
    yield SQLAlchemyUserDatabase(session, User)


bearer_transport = BearerTransport(
    tokenUrl=Constants.JWT_TOKEN_URL
)


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(
        secret=settings.secret,
        lifetime_seconds=settings.jwt_token_lifetime,
    )


auth_backend = AuthenticationBackend(
    name=Constants.JWT_AUTH_BACKEND_NAME,
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)


class UserManager(IntegerIDMixin, BaseUserManager[User, int]):

    async def get_by_email(self, email: str) -> Optional[User]:
        """Переопределяем для поиска по username вместо email."""
        # Ищем по username, так как email передается как username
        # Используем SQL запрос напрямую через сессию
        from sqlalchemy import select
        result = await self.user_db.session.execute(
            select(User).where(User.username == email)
        )
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        """Получить пользователя по username."""
        from sqlalchemy import select
        result = await self.user_db.session.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def validate_password(
        self,
        password: str,
        user: Union[UserCreate, User],
    ) -> None:
        try:
            validate_password(password)
        except ValueError as e:
            raise InvalidPasswordException(reason=str(e))

        # Проверяем, что username не содержится в пароле
        if hasattr(user, 'username') and user.username in password:
            raise InvalidPasswordException(
                reason="Пароль не должен содержать имя пользователя"
            )

    async def on_after_register(
            self, user: User, request: Optional[Request] = None
    ):
        logging.info(f'{Messages.USER_REGISTERED}{user.email}')


async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)

fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

current_user = fastapi_users.current_user(
    active=True
)
current_superuser = fastapi_users.current_user(
    active=True,
    superuser=True
)


async def current_manager(user: User = Depends(current_user)) -> User:
    '''Зависимость для получения текущего пользователя-менеджера'''
    if user.role not in [UserRole.MANAGER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=Constants.HTTP_403_FORBIDDEN,
            detail='Недостаточно прав. Требуется роль менеджера.'
        )
    return user


async def current_administrator(user: User = Depends(current_user)) -> User:
    '''Зависимость для получения текущего пользователя-администратора'''
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=Constants.HTTP_403_FORBIDDEN,
            detail='Недостаточно прав. Требуется роль администратора.'
        )
    return user


async def admin_or_manager(user: User = Depends(current_user)) -> User:
    '''Зависимость для получения администратора или менеджера'''
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=Constants.HTTP_403_FORBIDDEN,
            detail=(
                'Недостаточно прав. '
                'Требуется роль администратора или менеджера.'
            )
        )
    return user


async def optional_current_user() -> Optional[User]:
    '''Опциональная зависимость для получения текущего пользователя
    без требования авторизации. Всегда возвращает None для простоты.'''
    # Для создания пользователей неавторизованными пользователями
    # всегда возвращаем None, что означает "неавторизованный пользователь"
    return None
