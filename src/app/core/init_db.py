import contextlib

from fastapi_users.exceptions import UserAlreadyExists
from pydantic import EmailStr

from app.core.config import settings
from app.core.db import get_async_session
from app.core.user import get_user_db, get_user_manager
from app.logging import get_logger
from app.schemas.user import UserCreate

get_async_session_context = contextlib.asynccontextmanager(get_async_session)
get_user_db_context = contextlib.asynccontextmanager(get_user_db)
get_user_manager_context = contextlib.asynccontextmanager(get_user_manager)

logger = get_logger('init_db')


async def create_user(
    email: EmailStr,
    password: str,
    username: str,
    phone: str,
    tg_id: str,
    is_superuser: bool = False,
) -> None:
    logger.info(
        f'Создание пользователя: {username} (email: {email}, '
        f'суперпользователь: {is_superuser})',
    )
    try:
        async with get_async_session_context() as session:
            async with get_user_db_context(session) as user_db:
                async with get_user_manager_context(user_db) as user_manager:
                    user = await user_manager.create(
                        UserCreate(
                            email=email,
                            password=password,
                            username=username,
                            phone=phone,
                            tg_id=tg_id,
                            is_superuser=is_superuser,
                        ),
                    )
                    logger.info(
                        f'Пользователь успешно создан: {username} '
                        f'(ID: {user.id})',
                    )
    except UserAlreadyExists:
        logger.warning(
            f'Пользователь уже существует: {username} (email: {email})',
        )
    except Exception as e:
        # Ловим ошибку MultipleResultsFound и другие непредвиденные ошибки
        logger.error(
            f'Ошибка при создании пользователя {username}: {e}',
        )
        logger.info(
            f'Пропускаем создание пользователя {username} из-за ошибки',
        )


async def create_first_superuser() -> None:
    logger.info('Проверка создания первого суперпользователя')
    if (
        settings.first_superuser_email is not None
        and settings.first_superuser_password is not None
    ):
        logger.info('Создание первого суперпользователя')
        await create_user(
            email=settings.first_superuser_email,
            password=settings.first_superuser_password,
            username=settings.first_superuser_username,
            phone=settings.first_superuser_phone,
            tg_id=settings.first_superuser_tg_id,
            is_superuser=True,
        )
    else:
        logger.info(
            'Данные для первого суперпользователя не предоставлены, '
            'пропускаем создание',
        )
