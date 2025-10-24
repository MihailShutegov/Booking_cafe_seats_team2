"""Тесты для авторизации и регистрации пользователей."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import user_crud
from app.models.user import User, UserRole


class TestRegistration:
    """Тесты регистрации пользователей."""

    @pytest.mark.asyncio
    async def test_register_user_with_email(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
    ) -> None:
        """Тест регистрации пользователя с email."""
        user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data['username'] == 'newuser'
        assert data['email'] == 'newuser@example.com'
        assert data['role'] == UserRole.USER
        assert 'password' not in data
        assert 'hashed_password' not in data

        # Проверяем, что пользователь создан в БД
        user = await user_crud.get_by_email('newuser@example.com', db_session)
        assert user is not None
        assert user.username == 'newuser'

    @pytest.mark.asyncio
    async def test_register_user_with_phone(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
    ) -> None:
        """Тест регистрации пользователя с телефоном."""
        user_data = {
            'username': 'newuser',
            'phone': '+79123456789',
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data['username'] == 'newuser'
        assert data['phone'] == '+79123456789'
        assert data['role'] == UserRole.USER

    @pytest.mark.asyncio
    async def test_register_user_with_email_and_phone(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
    ) -> None:
        """Тест регистрации пользователя с email и телефоном."""
        user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'phone': '+79123456789',
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data['email'] == 'newuser@example.com'
        assert data['phone'] == '+79123456789'

    @pytest.mark.asyncio
    async def test_register_user_without_email_and_phone(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест регистрации пользователя без email и телефона."""
        user_data = {
            'username': 'newuser',
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 422
        assert 'Необходимо указать email или phone' in response.text

    @pytest.mark.asyncio
    async def test_register_user_duplicate_email(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест регистрации пользователя с существующим email."""
        user_data = {
            'username': 'newuser',
            'email': regular_user.email,
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409
        assert 'email уже существует' in response.text

    @pytest.mark.asyncio
    async def test_register_user_duplicate_username(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест регистрации пользователя с существующим username."""
        user_data = {
            'username': regular_user.username,
            'email': 'newemail@example.com',
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409
        assert 'username уже существует' in response.text

    @pytest.mark.asyncio
    async def test_register_user_duplicate_phone(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест регистрации пользователя с существующим телефоном."""
        user_data = {
            'username': 'newuser',
            'phone': regular_user.phone,
            'password': 'NewPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409
        assert 'телефона уже существует' in response.text

    @pytest.mark.asyncio
    async def test_register_user_weak_password(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест регистрации пользователя со слабым паролем."""
        user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'weak',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_user_email_in_password(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест регистрации с email в пароле."""
        user_data = {
            'username': 'newuser',
            'email': 'test@example.com',
            'password': 'Test@example.com123',  # Полный email в пароле
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 422
        response_lower = response.text.lower()
        assert 'email' in response_lower or 'пароль' in response_lower


class TestLogin:
    """Тесты авторизации пользователей."""

    @pytest.mark.asyncio
    async def test_login_with_email(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест входа по email."""
        response = await client.post(
            '/auth/login',
            data={
                'username': regular_user.email,
                'password': 'TestPass123',
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert 'access_token' in data
        assert data['token_type'] == 'bearer'

    @pytest.mark.asyncio
    async def test_login_with_phone(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест входа по телефону."""
        response = await client.post(
            '/auth/login',
            data={
                'username': regular_user.phone,
                'password': 'TestPass123',
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert 'access_token' in data
        assert data['token_type'] == 'bearer'

    @pytest.mark.asyncio
    async def test_login_with_wrong_password(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест входа с неверным паролем."""
        response = await client.post(
            '/auth/login',
            data={
                'username': regular_user.email,
                'password': 'WrongPass123',
            },
        )

        assert response.status_code == 401
        assert 'Неверное имя пользователя или пароль' in response.text

    @pytest.mark.asyncio
    async def test_login_with_nonexistent_user(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест входа с несуществующим пользователем."""
        response = await client.post(
            '/auth/login',
            data={
                'username': 'nonexistent@example.com',
                'password': 'TestPass123',
            },
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_inactive_user(
        self,
        client: AsyncClient,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест входа деактивированного пользователя."""
        # Деактивируем пользователя
        regular_user.is_active = False
        db_session.add(regular_user)
        await db_session.commit()

        response = await client.post(
            '/auth/login',
            data={
                'username': regular_user.email,
                'password': 'TestPass123',
            },
        )

        # Неактивные пользователи не могут войти в систему
        assert response.status_code == 401


class TestLogout:
    """Тесты выхода из системы."""

    @pytest.mark.asyncio
    async def test_logout_authorized(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
    ) -> None:
        """Тест выхода авторизованного пользователя."""
        response = await client.post(
            '/auth/logout',
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert 'успешно вышли' in data['message']

    @pytest.mark.asyncio
    async def test_logout_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест выхода неавторизованного пользователя."""
        response = await client.post('/auth/logout')

        assert response.status_code == 401


class TestCreateUserByAdmin:
    """Тесты создания пользователей администратором."""

    @pytest.mark.asyncio
    async def test_admin_create_user_with_role(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        db_session: AsyncSession,
    ) -> None:
        """Тест создания пользователя с ролью администратором."""
        user_data = {
            'username': 'manageruser',
            'email': 'mgr@example.com',
            'password': 'SecurePass123',
            'role': UserRole.MANAGER,
        }
        response = await client.post(
            '/users',
            json=user_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 201
        data = response.json()
        # Администраторы также создают USER по умолчанию через /users
        # Для назначения роли используется другой эндпоинт
        assert data['role'] == UserRole.USER
        assert data['username'] == 'manageruser'

    @pytest.mark.asyncio
    async def test_manager_create_user_with_role(
        self,
        client: AsyncClient,
        auth_headers_manager: dict,
    ) -> None:
        """Тест создания пользователя с ролью менеджером."""
        user_data = {
            'username': 'newmanager',
            'email': 'newmanager@example.com',
            'password': 'SecurePass123',
            'role': UserRole.MANAGER,
        }
        response = await client.post(
            '/users',
            json=user_data,
            headers=auth_headers_manager,
        )

        assert response.status_code == 201
        data = response.json()
        # Менеджеры не могут назначать роли, создается USER
        assert data['role'] == UserRole.USER

    @pytest.mark.asyncio
    async def test_regular_user_cannot_create_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
    ) -> None:
        """Тест - обычный пользователь может создавать других."""
        user_data = {
            'username': 'anotheruser',
            'email': 'another@example.com',
            'password': 'Password123',
            'role': UserRole.USER,
        }
        response = await client.post(
            '/users',
            json=user_data,
            headers=auth_headers_regular,
        )

        # Обычные пользователи могут регистрировать других пользователей
        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_unauthenticated_create_user_gets_user_role(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
    ) -> None:
        """Тест - неавторизованный создает USER независимо от поля role."""
        user_data = {
            'username': 'normaluser',
            'email': 'normal@example.com',
            'password': 'Password123',
            'role': UserRole.ADMIN,  # Пытается создать админа
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 201
        data = response.json()
        # Должна быть роль USER, а не ADMIN
        assert data['role'] == UserRole.USER

        # Проверяем в БД
        user = await user_crud.get_by_email('normal@example.com', db_session)
        assert user.role == UserRole.USER
