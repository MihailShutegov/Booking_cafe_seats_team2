from typing import TYPE_CHECKING, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Messages

if TYPE_CHECKING:
    from app.crud.user import CRUDUser


def validate_not_self_deletion(admin_id: int, target_id: int) -> None:
    """Валидация: администратор не может удалить сам себя.

    Args:
        admin_id: ID администратора
        target_id: ID пользователя для удаления

    Raises:
        HTTPException: Если admin_id == target_id

    """
    if admin_id == target_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=Messages.CANNOT_DELETE_SELF_MSG,
        )


async def validate_email_uniqueness(
    email: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности email.

    Args:
        email: Email для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если email уже существует

    """
    if not email:
        return

    existing_user = await user_crud.get_by_email(email, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError('Пользователь с таким email уже существует')


async def validate_username_uniqueness(
    username: str,
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности username.

    Args:
        username: Username для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если username уже существует

    """
    existing_user = await user_crud.get_by_username(username, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError('Пользователь с таким username уже существует')


async def validate_phone_uniqueness(
    phone: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности phone.

    Args:
        phone: Phone для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если phone уже существует

    """
    if not phone:
        return

    existing_user = await user_crud.get_by_attribute('phone', phone, session)

    if existing_user and existing_user.id != exclude_user_id:
        raise ValueError(
            'Пользователь с таким номером телефона уже существует',
        )


async def validate_user_uniqueness(
    email: Optional[str],
    username: str,
    phone: Optional[str],
    session: AsyncSession,
    user_crud: 'CRUDUser',
    exclude_user_id: Optional[int] = None,
) -> None:
    """Валидация уникальности всех полей пользователя.

    Args:
        email: Email для проверки
        username: Username для проверки
        phone: Phone для проверки
        session: Сессия БД
        user_crud: Экземпляр CRUDUser
        exclude_user_id: ID пользователя для исключения из проверки

    Raises:
        ValueError: Если любое поле уже существует

    """
    await validate_email_uniqueness(
        email, session, user_crud, exclude_user_id,
    )
    await validate_username_uniqueness(
        username, session, user_crud, exclude_user_id,
    )
    await validate_phone_uniqueness(
        phone, session, user_crud, exclude_user_id,
    )
