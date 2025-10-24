"""Тесты для эндпоинтов пользователей."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole


class TestGetCurrentUser:
    """Тесты получения данных текущего пользователя."""

    @pytest.mark.asyncio
    async def test_get_current_user_authorized(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        regular_user: User,
    ) -> None:
        """Тест получения данных текущего авторизованного пользователя."""
        response = await client.get(
            '/users/me',
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == regular_user.id
        assert data['username'] == regular_user.username
        assert data['email'] == regular_user.email

    @pytest.mark.asyncio
    async def test_get_current_user_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест получения данных без авторизации."""
        response = await client.get('/users/me')
        assert response.status_code == 401


class TestUpdateCurrentUser:
    """Тесты обновления данных текущего пользователя."""

    @pytest.mark.asyncio
    async def test_update_current_user_username(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест обновления username текущего пользователя."""
        update_data = {'username': 'updatedname'}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['username'] == 'updatedname'

        # Проверяем в БД
        await db_session.refresh(regular_user)
        assert regular_user.username == 'updatedname'

    @pytest.mark.asyncio
    async def test_update_current_user_email(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест обновления email текущего пользователя."""
        update_data = {'email': 'newemail@example.com'}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['email'] == 'newemail@example.com'

    @pytest.mark.asyncio
    async def test_update_current_user_password(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
    ) -> None:
        """Тест обновления пароля текущего пользователя."""
        update_data = {'password': 'NewPassword123'}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 200

        # Проверяем, что можем войти с новым паролем
        login_response = await client.post(
            '/auth/login',
            data={
                'username': response.json()['email'],
                'password': 'NewPassword123',
            },
        )
        assert login_response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_current_user_duplicate_email(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        manager_user: User,
    ) -> None:
        """Тест обновления email на существующий."""
        update_data = {'email': manager_user.email}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 409
        assert 'email уже существует' in response.text

    @pytest.mark.asyncio
    async def test_update_current_user_duplicate_username(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        manager_user: User,
    ) -> None:
        """Тест обновления username на существующий."""
        update_data = {'username': manager_user.username}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 409
        assert 'username уже существует' in response.text

    @pytest.mark.asyncio
    async def test_update_current_user_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест обновления без авторизации."""
        update_data = {'username': 'newname'}
        response = await client.patch('/users/me', json=update_data)

        assert response.status_code == 401


class TestGetAllUsers:
    """Тесты получения списка всех пользователей."""

    @pytest.mark.asyncio
    async def test_get_all_users_as_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
        manager_user: User,
        admin_user: User,
    ) -> None:
        """Тест получения всех пользователей администратором."""
        response = await client.get(
            '/users',
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        user_ids = [u['id'] for u in data]
        assert regular_user.id in user_ids
        assert manager_user.id in user_ids
        assert admin_user.id in user_ids

    @pytest.mark.asyncio
    async def test_get_all_users_as_manager(
        self,
        client: AsyncClient,
        auth_headers_manager: dict,
    ) -> None:
        """Тест получения всех пользователей менеджером."""
        response = await client.get(
            '/users',
            headers=auth_headers_manager,
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_all_users_as_regular_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
    ) -> None:
        """Тест - обычный пользователь не может получить список."""
        response = await client.get(
            '/users',
            headers=auth_headers_regular,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_get_all_users_unauthorized(
        self,
        client: AsyncClient,
    ) -> None:
        """Тест получения списка без авторизации."""
        response = await client.get('/users')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_all_users_pagination(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
    ) -> None:
        """Тест пагинации списка пользователей."""
        response = await client.get(
            '/users?skip=0&limit=2',
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2


class TestGetUserById:
    """Тесты получения пользователя по ID."""

    @pytest.mark.asyncio
    async def test_get_user_by_id_as_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
    ) -> None:
        """Тест получения пользователя по ID администратором."""
        response = await client.get(
            f'/users/{regular_user.id}',
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == regular_user.id
        assert data['username'] == regular_user.username

    @pytest.mark.asyncio
    async def test_get_user_by_id_as_manager(
        self,
        client: AsyncClient,
        auth_headers_manager: dict,
        regular_user: User,
    ) -> None:
        """Тест получения пользователя по ID менеджером."""
        response = await client.get(
            f'/users/{regular_user.id}',
            headers=auth_headers_manager,
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_user_by_id_as_regular_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        manager_user: User,
    ) -> None:
        """Тест - обычный пользователь не может получить другого."""
        response = await client.get(
            f'/users/{manager_user.id}',
            headers=auth_headers_regular,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_get_nonexistent_user(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
    ) -> None:
        """Тест получения несуществующего пользователя."""
        response = await client.get(
            '/users/99999',
            headers=auth_headers_admin,
        )

        assert response.status_code == 404


class TestUpdateUserById:
    """Тесты обновления пользователя по ID."""

    @pytest.mark.asyncio
    async def test_update_user_by_id_as_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест обновления пользователя администратором."""
        update_data = {'username': 'adminupdated'}
        response = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['username'] == 'adminupdated'

        # Проверяем в БД
        await db_session.refresh(regular_user)
        assert regular_user.username == 'adminupdated'

    @pytest.mark.asyncio
    async def test_update_user_role_as_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест обновления роли пользователя администратором."""
        update_data = {'role': UserRole.MANAGER}
        response = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['role'] == UserRole.MANAGER

        # Проверяем в БД
        await db_session.refresh(regular_user)
        assert regular_user.role == UserRole.MANAGER

    @pytest.mark.asyncio
    async def test_update_user_by_id_as_manager(
        self,
        client: AsyncClient,
        auth_headers_manager: dict,
        regular_user: User,
    ) -> None:
        """Тест обновления пользователя менеджером."""
        update_data = {'username': 'managerupdated'}
        response = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data,
            headers=auth_headers_manager,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['username'] == 'managerupdated'

    @pytest.mark.asyncio
    async def test_update_user_by_id_as_regular_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        manager_user: User,
    ) -> None:
        """Тест - обычный пользователь не может обновлять других."""
        update_data = {'username': 'hacked'}
        response = await client.patch(
            f'/users/{manager_user.id}',
            json=update_data,
            headers=auth_headers_regular,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_update_nonexistent_user(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
    ) -> None:
        """Тест обновления несуществующего пользователя."""
        update_data = {'username': 'newname'}
        response = await client.patch(
            '/users/99999',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_user_duplicate_email(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
        manager_user: User,
    ) -> None:
        """Тест обновления на существующий email."""
        update_data = {'email': manager_user.email}
        response = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 409
        assert 'email уже существует' in response.text

    @pytest.mark.asyncio
    async def test_update_user_same_email(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
    ) -> None:
        """Тест обновления пользователя с тем же email (должно работать)."""
        update_data = {
            'email': regular_user.email,
            'username': 'newusername',
        }
        response = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data,
            headers=auth_headers_admin,
        )

        assert response.status_code == 200
        data = response.json()
        assert data['email'] == regular_user.email
        assert data['username'] == 'newusername'


class TestDeleteUser:
    """Тесты деактивации пользователей."""

    @pytest.mark.asyncio
    async def test_delete_user_as_admin(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
        db_session: AsyncSession,
    ) -> None:
        """Тест деактивации пользователя администратором."""
        response = await client.delete(
            f'/users/{regular_user.id}',
            headers=auth_headers_admin,
        )

        assert response.status_code == 204

        # Проверяем, что пользователь деактивирован
        await db_session.refresh(regular_user)
        assert regular_user.is_active is False

    @pytest.mark.asyncio
    async def test_delete_user_as_manager(
        self,
        client: AsyncClient,
        auth_headers_manager: dict,
        regular_user: User,
    ) -> None:
        """Тест - менеджер не может деактивировать пользователей."""
        response = await client.delete(
            f'/users/{regular_user.id}',
            headers=auth_headers_manager,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_delete_user_as_regular_user(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        manager_user: User,
    ) -> None:
        """Тест - обычный пользователь не может деактивировать других."""
        response = await client.delete(
            f'/users/{manager_user.id}',
            headers=auth_headers_regular,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_admin_cannot_delete_self(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        admin_user: User,
    ) -> None:
        """Тест - администратор не может деактивировать сам себя."""
        response = await client.delete(
            f'/users/{admin_user.id}',
            headers=auth_headers_admin,
        )

        assert response.status_code == 400
        assert 'Нельзя удалить самого себя' in response.text

    @pytest.mark.asyncio
    async def test_delete_nonexistent_user(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
    ) -> None:
        """Тест деактивации несуществующего пользователя."""
        response = await client.delete(
            '/users/99999',
            headers=auth_headers_admin,
        )

        assert response.status_code == 404


class TestApiValidators:
    """Тесты валидаторов на уровне API."""

    @pytest.mark.asyncio
    async def test_validate_not_self_deletion(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        admin_user: User,
    ) -> None:
        """Тест валидатора self-deletion."""
        response = await client.delete(
            f'/users/{admin_user.id}',
            headers=auth_headers_admin,
        )

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_validate_email_uniqueness_on_create(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест валидации уникальности email при создании."""
        user_data = {
            'username': 'newuser',
            'email': regular_user.email,
            'password': 'TestPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409

    @pytest.mark.asyncio
    async def test_validate_username_uniqueness_on_create(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест валидации уникальности username при создании."""
        user_data = {
            'username': regular_user.username,
            'email': 'unique@example.com',
            'password': 'TestPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409

    @pytest.mark.asyncio
    async def test_validate_phone_uniqueness_on_create(
        self,
        client: AsyncClient,
        regular_user: User,
    ) -> None:
        """Тест валидации уникальности телефона при создании."""
        user_data = {
            'username': 'newuser',
            'phone': regular_user.phone,
            'password': 'TestPass123',
        }
        response = await client.post('/users', json=user_data)

        assert response.status_code == 409


class TestComplexScenarios:
    """Тесты сложных сценариев."""

    @pytest.mark.asyncio
    async def test_full_user_lifecycle(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        db_session: AsyncSession,
    ) -> None:
        """Тест полного жизненного цикла пользователя."""
        # 1. Создание
        user_data = {
            'username': 'lifecycleuser',
            'email': 'lifecycle@example.com',
            'password': 'LifePass123',
        }
        create_response = await client.post('/users', json=user_data)
        assert create_response.status_code == 201
        user_id = create_response.json()['id']

        # 2. Чтение
        get_response = await client.get(
            f'/users/{user_id}',
            headers=auth_headers_admin,
        )
        assert get_response.status_code == 200

        # 3. Обновление
        update_data = {'username': 'lifecycleupdated'}
        update_response = await client.patch(
            f'/users/{user_id}',
            json=update_data,
            headers=auth_headers_admin,
        )
        assert update_response.status_code == 200
        assert update_response.json()['username'] == 'lifecycleupdated'

        # 4. Деактивация
        delete_response = await client.delete(
            f'/users/{user_id}',
            headers=auth_headers_admin,
        )
        assert delete_response.status_code == 204

        # 5. Проверка, что деактивирован
        get_after_delete = await client.get(
            f'/users/{user_id}',
            headers=auth_headers_admin,
        )
        assert get_after_delete.status_code == 404

    @pytest.mark.asyncio
    async def test_role_escalation_prevention(
        self,
        client: AsyncClient,
        auth_headers_regular: dict,
        regular_user: User,
    ) -> None:
        """Тест предотвращения повышения роли обычным пользователем."""
        # Пытаемся обновить свою роль на админа
        update_data = {'role': UserRole.ADMIN}
        response = await client.patch(
            '/users/me',
            json=update_data,
            headers=auth_headers_regular,
        )

        # Роль не должна измениться (поле role не в UserUpdate)
        assert response.status_code == 200
        assert response.json()['role'] == UserRole.USER

    @pytest.mark.asyncio
    async def test_concurrent_update_same_user(
        self,
        client: AsyncClient,
        auth_headers_admin: dict,
        regular_user: User,
    ) -> None:
        """Тест одновременного обновления одного пользователя."""
        update_data_1 = {'username': 'update1'}
        update_data_2 = {'email': 'update2@example.com'}

        response_1 = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data_1,
            headers=auth_headers_admin,
        )

        response_2 = await client.patch(
            f'/users/{regular_user.id}',
            json=update_data_2,
            headers=auth_headers_admin,
        )

        assert response_1.status_code == 200
        assert response_2.status_code == 200

        # Оба обновления должны применится
        final_response = await client.get(
            f'/users/{regular_user.id}',
            headers=auth_headers_admin,
        )
        data = final_response.json()
        assert data['username'] == 'update1'
        assert data['email'] == 'update2@example.com'
