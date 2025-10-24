"""Тесты для CRUD операций с пользователями."""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import user_crud
from app.models.user import User, UserRole
from app.schemas.user import UserCreateByAdmin, UserUpdate, UserUpdateRole


class TestUserCRUDRead:
    """Тесты чтения пользователей через CRUD."""

    @pytest.mark.asyncio
    async def test_get_user_by_id(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения пользователя по ID."""
        user = await user_crud.get(regular_user.id, db_session)
        assert user is not None
        assert user.id == regular_user.id
        assert user.username == regular_user.username
        assert user.email == regular_user.email

    @pytest.mark.asyncio
    async def test_get_nonexistent_user(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест получения несуществующего пользователя."""
        user = await user_crud.get(99999, db_session)
        assert user is None

    @pytest.mark.asyncio
    async def test_get_inactive_user_excluded(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест - неактивный пользователь не возвращается через get."""
        # Деактивируем пользователя
        regular_user.is_active = False
        db_session.add(regular_user)
        await db_session.commit()

        user = await user_crud.get(regular_user.id, db_session)
        assert user is None

    @pytest.mark.asyncio
    async def test_get_inactive_user_included(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения неактивного через get_including_inactive."""
        # Деактивируем пользователя
        regular_user.is_active = False
        db_session.add(regular_user)
        await db_session.commit()

        user = await user_crud.get_including_inactive(
            regular_user.id,
            db_session,
        )
        assert user is not None
        assert user.id == regular_user.id

    @pytest.mark.asyncio
    async def test_get_by_email(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения пользователя по email."""
        user = await user_crud.get_by_email(regular_user.email, db_session)
        assert user is not None
        assert user.email == regular_user.email

    @pytest.mark.asyncio
    async def test_get_by_username(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения пользователя по username."""
        user = await user_crud.get_by_username(
            regular_user.username,
            db_session,
        )
        assert user is not None
        assert user.username == regular_user.username

    @pytest.mark.asyncio
    async def test_get_by_email_or_phone_with_email(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения по email через get_by_email_or_phone."""
        user = await user_crud.get_by_email_or_phone(
            regular_user.email,
            db_session,
        )
        assert user is not None
        assert user.id == regular_user.id

    @pytest.mark.asyncio
    async def test_get_by_email_or_phone_with_phone(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест получения по phone через get_by_email_or_phone."""
        user = await user_crud.get_by_email_or_phone(
            regular_user.phone,
            db_session,
        )
        assert user is not None
        assert user.id == regular_user.id

    @pytest.mark.asyncio
    async def test_get_multi(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
        admin_user: User,
    ) -> None:
        """Тест получения списка пользователей."""
        users = await user_crud.get_multi(db_session)
        assert len(users) >= 3
        user_ids = [u.id for u in users]
        assert regular_user.id in user_ids
        assert manager_user.id in user_ids
        assert admin_user.id in user_ids

    @pytest.mark.asyncio
    async def test_get_multi_excludes_inactive(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест - get_multi исключает неактивных."""
        # Деактивируем одного пользователя
        manager_user.is_active = False
        db_session.add(manager_user)
        await db_session.commit()

        users = await user_crud.get_multi(db_session)
        user_ids = [u.id for u in users]
        assert regular_user.id in user_ids
        assert manager_user.id not in user_ids

    @pytest.mark.asyncio
    async def test_get_all_including_inactive(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест получения всех пользователей включая неактивных."""
        # Деактивируем одного пользователя
        manager_user.is_active = False
        db_session.add(manager_user)
        await db_session.commit()

        users = await user_crud.get_all_including_inactive(db_session)
        user_ids = [u.id for u in users]
        assert regular_user.id in user_ids
        assert manager_user.id in user_ids

    @pytest.mark.asyncio
    async def test_get_by_role(
        self,
        db_session: AsyncSession,
        regular_user: User,
        manager_user: User,
        admin_user: User,
    ) -> None:
        """Тест получения пользователей по роли."""
        managers = await user_crud.get_by_role(UserRole.MANAGER, db_session)
        assert len(managers) >= 1
        assert manager_user.id in [u.id for u in managers]

        admins = await user_crud.get_by_role(UserRole.ADMIN, db_session)
        assert len(admins) >= 1
        assert admin_user.id in [u.id for u in admins]


class TestUserCRUDCreate:
    """Тесты создания пользователей через CRUD."""

    @pytest.mark.asyncio
    async def test_create_user(
        self,
        db_session: AsyncSession,
        user_manager,
    ) -> None:
        """Тест создания пользователя."""
        user_data = UserCreateByAdmin(
            username='newuser',
            email='newuser@example.com',
            password='NewPass123',
            role=UserRole.USER,
        )

        user = await user_crud.create_user(
            user_data,
            db_session,
            user_manager,
        )

        assert user.id is not None
        assert user.username == 'newuser'
        assert user.email == 'newuser@example.com'
        assert user.role == UserRole.USER
        assert user.is_active is True
        assert user.hashed_password != 'NewPass123'  # Должен быть хеш

    @pytest.mark.asyncio
    async def test_create_user_with_phone_only(
        self,
        db_session: AsyncSession,
        user_manager,
    ) -> None:
        """Тест создания пользователя только с телефоном."""
        user_data = UserCreateByAdmin(
            username='phoneuser',
            phone='+79999999999',
            password='PhonePass123',
            role=UserRole.USER,
        )

        user = await user_crud.create_user(
            user_data,
            db_session,
            user_manager,
        )

        assert user.phone == '+79999999999'
        assert user.email is None

    @pytest.mark.asyncio
    async def test_create_user_with_manager_role(
        self,
        db_session: AsyncSession,
        user_manager,
    ) -> None:
        """Тест создания пользователя с ролью менеджера."""
        user_data = UserCreateByAdmin(
            username='newmanager',
            email='newmanager@example.com',
            password='ManagerPass123',
            role=UserRole.MANAGER,
        )

        user = await user_crud.create_user(
            user_data,
            db_session,
            user_manager,
        )

        assert user.role == UserRole.MANAGER


class TestUserCRUDUpdate:
    """Тесты обновления пользователей через CRUD."""

    @pytest.mark.asyncio
    async def test_update_user_username(
        self,
        db_session: AsyncSession,
        regular_user: User,
        user_manager,
    ) -> None:
        """Тест обновления username пользователя."""
        update_data = UserUpdate(username='updatedusername')

        updated_user = await user_crud.update_user(
            regular_user.id,
            update_data,
            db_session,
            user_manager,
            regular_user,
        )

        assert updated_user is not None
        assert updated_user.username == 'updatedusername'

    @pytest.mark.asyncio
    async def test_update_user_email(
        self,
        db_session: AsyncSession,
        regular_user: User,
        user_manager,
    ) -> None:
        """Тест обновления email пользователя."""
        update_data = UserUpdate(email='updated@example.com')

        updated_user = await user_crud.update_user(
            regular_user.id,
            update_data,
            db_session,
            user_manager,
            regular_user,
        )

        assert updated_user.email == 'updated@example.com'

    @pytest.mark.asyncio
    async def test_update_user_password(
        self,
        db_session: AsyncSession,
        regular_user: User,
        user_manager,
    ) -> None:
        """Тест обновления пароля пользователя."""
        old_hash = regular_user.hashed_password
        update_data = UserUpdate(password='NewPassword123')

        updated_user = await user_crud.update_user(
            regular_user.id,
            update_data,
            db_session,
            user_manager,
            regular_user,
        )

        assert updated_user.hashed_password != old_hash
        # Проверяем, что новый пароль валиден
        assert user_manager.password_helper.verify_and_update(
            'NewPassword123',
            updated_user.hashed_password,
        )[0]

    @pytest.mark.asyncio
    async def test_update_user_role(
        self,
        db_session: AsyncSession,
        regular_user: User,
        user_manager,
    ) -> None:
        """Тест обновления роли пользователя."""
        update_data = UserUpdateRole(role=UserRole.MANAGER)

        updated_user = await user_crud.update_user(
            regular_user.id,
            update_data,
            db_session,
            user_manager,
            regular_user,
        )

        assert updated_user.role == UserRole.MANAGER

    @pytest.mark.asyncio
    async def test_update_nonexistent_user(
        self,
        db_session: AsyncSession,
        user_manager,
    ) -> None:
        """Тест обновления несуществующего пользователя."""
        update_data = UserUpdate(username='newname')

        updated_user = await user_crud.update_user(
            99999,
            update_data,
            db_session,
            user_manager,
        )

        assert updated_user is None


class TestUserCRUDDelete:
    """Тесты деактивации пользователей через CRUD."""

    @pytest.mark.asyncio
    async def test_deactivate_user(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест деактивации пользователя."""
        deactivated = await user_crud.deactivate(
            regular_user.id,
            db_session,
        )

        assert deactivated is not None
        assert deactivated.is_active is False

        # Проверяем, что пользователь больше не возвращается через get
        user = await user_crud.get(regular_user.id, db_session)
        assert user is None

    @pytest.mark.asyncio
    async def test_deactivate_nonexistent_user(
        self,
        db_session: AsyncSession,
    ) -> None:
        """Тест деактивации несуществующего пользователя."""
        result = await user_crud.deactivate(99999, db_session)
        assert result is None

    @pytest.mark.asyncio
    async def test_soft_delete_alias(
        self,
        db_session: AsyncSession,
        regular_user: User,
    ) -> None:
        """Тест алиаса soft_delete для deactivate."""
        result = await user_crud.soft_delete(
            regular_user.id,
            db_session,
        )

        assert result is not None
        assert result.is_active is False
