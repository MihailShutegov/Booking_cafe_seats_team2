from typing import Optional, Union

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import validate_user_uniqueness
from app.core.constants import Messages
from app.crud.user import user_crud
from app.models.user import User
from app.schemas.user import UserUpdate, UserUpdateRole


async def update_user(
    user_id: int,
    user_update: Union[UserUpdate, UserUpdateRole],
    session: AsyncSession,
    user_manager,
    target_user: User,
    current: Optional[User] = None,
):
    """Обновить пользователя с проверкой уникальности полей."""
    update_data = user_update.model_dump(exclude_unset=True)
    email_to_check = update_data.get('email', target_user.email)
    username_to_check = update_data.get('username', target_user.username)
    phone_to_check = update_data.get('phone', target_user.phone)

    try:
        await validate_user_uniqueness(
            email_to_check,
            username_to_check,
            phone_to_check,
            session,
            user_crud,
            exclude_user_id=target_user.id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )

    updated_user = await user_crud.update_user(
        user_id,
        user_update,
        session,
        user_manager,
        current,
    )
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=Messages.USER_NOT_FOUND_MSG,
        )

    return updated_user
