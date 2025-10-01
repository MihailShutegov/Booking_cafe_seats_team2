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

from src.core.config import settings
from src.core.constants import Constants, Messages
from src.core.db import get_async_session
from src.models.user import User, UserRole
from src.schemas.user import UserCreate
from src.schemas.validators import validate_password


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

    async def validate_password(
        self,
        password: str,
        user: Union[UserCreate, User],
    ) -> None:
        try:
            validate_password(password)
        except ValueError as e:
            raise InvalidPasswordException(reason=str(e))

        if user.email in password:
            raise InvalidPasswordException(
                reason=Messages.EMAIL_IN_PASSWORD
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
    '''Зависимость для получения текущего пользователя-ассистента'''
    if not user.role == UserRole.MANAGER:
        raise HTTPException(
            status_code=Constants.HTTP_403_FORBIDDEN,
            detail='Недостаточно прав. Требуется роль менеджера.'
        )
    return user


async def current_administrator(user: User = Depends(current_user)) -> User:
    '''Зависимость для получения текущего пользователя-администратора'''
    if not user.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=Constants.HTTP_403_FORBIDDEN,
            detail='Недостаточно прав. Требуется роль администратора.'
        )
    return user
