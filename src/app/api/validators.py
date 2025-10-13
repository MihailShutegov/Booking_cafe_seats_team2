from typing import TYPE_CHECKING, Optional

from fastapi import Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Descriptions, Messages
from app.core.db import get_async_session
from app.core.user import current_user
from app.crud.cafes import cafes_crud
from app.models.user import User, UserRole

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


async def check_manager_access_to_cafe(
    user: User, cafe_id: int, session: AsyncSession,
) -> None:
    """Проверяет, имеет ли менеджер доступ к указанному кафе.

    Args:
        user: Текущий пользователь
        cafe_id: ID кафе
        session: Сессия БД

    Raises:
        HTTPException: Если менеджер не имеет доступа к кафе

    """
    if user.role == UserRole.MANAGER:
        # Используем CRUD для проверки доступа
        has_access = await cafes_crud.check_manager_access(
            session, user, cafe_id,
        )

        if not has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=Messages.CAFE_ACCESS_DENIED_MSG,
            )


async def get_and_validate_cafe(
    cafe_id: int,
    session: AsyncSession,
    user: User,
) -> None:
    """Проверяет существование кафе и доступ к нему.

    Args:
        cafe_id: ID кафе
        session: Сессия БД
        user: Текущий пользователь

    Raises:
        HTTPException: Если кафе не найдено или доступ запрещен

    """
    cafe = await cafes_crud.get(session, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.CAFE_NOT_FOUND_MSG,
        )
    await check_manager_access_to_cafe(user, cafe_id, session)


async def admin_or_manager_with_cafe_access(
    cafe_id: int = Path(..., description=Descriptions.CAFE_ID_DESCRIPTION),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
) -> User:
    """Зависимость: разрешает доступ только ADMIN/MANAGER с правами на кафе.

    Args:
        cafe_id: ID кафе
        session: Сессия БД
        user: Текущий пользователь

    Returns:
        User: Текущий пользователь

    Raises:
        HTTPException: Если доступ запрещен

    """
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=Messages.ACCESS_DENIED_MSG,
        )
    await get_and_validate_cafe(cafe_id, session, user)
    return user
