from fastapi import HTTPException, status

from app.core.constants import Messages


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
