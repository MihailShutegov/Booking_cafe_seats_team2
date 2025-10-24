"""Тесты для валидаторов API уровня."""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    validate_email_uniqueness,
    validate_not_self_deletion,
    validate_phone_uniqueness,
    validate_user_uniqueness,
    validate_username_uniqueness,
)
from app.crud.user import user_crud
from app.models.user import User


class TestValidateNotSelfDeletion:
    """Тесты валидатора self-deletion."""

    def test_validate_not_self_deletion_same_id(self) -> None:
        """Тест - нельзя удалить самого себя."""
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            validate_not_self_deletion(1, 1)

        assert exc_info.value.status_code == 400
        assert 'Нельзя удалить самого себя' in exc_info.value.detail

    def test_validate_not_self_deletion_different_id(self) -> None:
        """Тест - можно удалить другого пользователя."""
        # Не должно вызвать исключение
        validate_not_self_deletion(1, 2)
        validate_not_self_deletion(5, 10)


class TestValidateEmailUniqueness:
    """Тесты валидатора уникальности email."""

    @pytest.mark.asyncio
    async def test_email_unique(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации уникального email."""
        # Не должно вызвать исключение
        await validate_email_uniqueness(
            'unique@example.com',
            db_session,
            user_crud,
        )

    @pytest.mark.asyncio
    async def test_email_duplicate(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося email."""
        with pytest.raises(ValueError) as exc_info:
            await validate_email_uniqueness(
                regular_user.email,
                db_session,
                user_crud,
            )

        assert 'email уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_email_none(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации None email."""
        # Не должно вызвать исключение
        await validate_email_uniqueness(None, db_session, user_crud)

    @pytest.mark.asyncio
    async def test_email_duplicate_excluded(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося email с исключением."""
        # Не должно вызвать исключение, т.к. это тот же пользователь
        await validate_email_uniqueness(
            regular_user.email,
            db_session,
            user_crud,
            exclude_user_id=regular_user.id,
        )

    @pytest.mark.asyncio
    async def test_email_duplicate_different_user(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест валидации дублирующегося email другого пользователя."""
        with pytest.raises(ValueError) as exc_info:
            await validate_email_uniqueness(
                regular_user.email,
                db_session,
                user_crud,
                exclude_user_id=manager_user.id,
            )

        assert 'email уже существует' in str(exc_info.value)


class TestValidateUsernameUniqueness:
    """Тесты валидатора уникальности username."""

    @pytest.mark.asyncio
    async def test_username_unique(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации уникального username."""
        await validate_username_uniqueness(
            'uniqueusername',
            db_session,
            user_crud,
        )

    @pytest.mark.asyncio
    async def test_username_duplicate(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося username."""
        with pytest.raises(ValueError) as exc_info:
            await validate_username_uniqueness(
                regular_user.username,
                db_session,
                user_crud,
            )

        assert 'username уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_username_duplicate_excluded(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося username с исключением."""
        await validate_username_uniqueness(
            regular_user.username,
            db_session,
            user_crud,
            exclude_user_id=regular_user.id,
        )

    @pytest.mark.asyncio
    async def test_username_duplicate_different_user(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест валидации дублирующегося username другого пользователя."""
        with pytest.raises(ValueError) as exc_info:
            await validate_username_uniqueness(
                regular_user.username,
                db_session,
                user_crud,
                exclude_user_id=manager_user.id,
            )

        assert 'username уже существует' in str(exc_info.value)


class TestValidatePhoneUniqueness:
    """Тесты валидатора уникальности телефона."""

    @pytest.mark.asyncio
    async def test_phone_unique(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации уникального телефона."""
        await validate_phone_uniqueness(
            '+79999999999',
            db_session,
            user_crud,
        )

    @pytest.mark.asyncio
    async def test_phone_duplicate(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося телефона."""
        with pytest.raises(ValueError) as exc_info:
            await validate_phone_uniqueness(
                regular_user.phone,
                db_session,
                user_crud,
            )

        assert 'телефона уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_phone_none(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации None телефона."""
        await validate_phone_uniqueness(None, db_session, user_crud)

    @pytest.mark.asyncio
    async def test_phone_duplicate_excluded(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации дублирующегося телефона с исключением."""
        await validate_phone_uniqueness(
            regular_user.phone,
            db_session,
            user_crud,
            exclude_user_id=regular_user.id,
        )

    @pytest.mark.asyncio
    async def test_phone_duplicate_different_user(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест валидации дублирующегося телефона другого пользователя."""
        with pytest.raises(ValueError) as exc_info:
            await validate_phone_uniqueness(
                regular_user.phone,
                db_session,
                user_crud,
                exclude_user_id=manager_user.id,
            )

        assert 'телефона уже существует' in str(exc_info.value)


class TestValidateUserUniqueness:
    """Тесты валидатора уникальности всех полей пользователя."""

    @pytest.mark.asyncio
    async def test_all_fields_unique(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации всех уникальных полей."""
        await validate_user_uniqueness(
            'unique@example.com',
            'uniqueusername',
            '+79999999999',
            db_session,
            user_crud,
        )

    @pytest.mark.asyncio
    async def test_duplicate_email_fails(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации - дублирующийся email."""
        with pytest.raises(ValueError) as exc_info:
            await validate_user_uniqueness(
                regular_user.email,
                'uniqueusername',
                '+79999999999',
                db_session,
                user_crud,
            )

        assert 'email уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_duplicate_username_fails(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации - дублирующийся username."""
        with pytest.raises(ValueError) as exc_info:
            await validate_user_uniqueness(
                'unique@example.com',
                regular_user.username,
                '+79999999999',
                db_session,
                user_crud,
            )

        assert 'username уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_duplicate_phone_fails(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации - дублирующийся телефон."""
        with pytest.raises(ValueError) as exc_info:
            await validate_user_uniqueness(
                'unique@example.com',
                'uniqueusername',
                regular_user.phone,
                db_session,
                user_crud,
            )

        assert 'телефона уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_all_fields_with_exclusion(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест валидации полей с исключением (обновление того же)."""
        await validate_user_uniqueness(
            regular_user.email,
            regular_user.username,
            regular_user.phone,
            db_session,
            user_crud,
            exclude_user_id=regular_user.id,
        )

    @pytest.mark.asyncio
    async def test_partial_exclusion_fails(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест - исключение не защищает от других пользователей."""
        with pytest.raises(ValueError) as exc_info:
            await validate_user_uniqueness(
                regular_user.email,
                'uniqueusername',
                '+79999999999',
                db_session,
                user_crud,
                exclude_user_id=manager_user.id,
            )

        assert 'email уже существует' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_with_none_values(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест валидации с None значениями."""
        await validate_user_uniqueness(
            None,
            'uniqueusername',
            None,
            db_session,
            user_crud,
        )
