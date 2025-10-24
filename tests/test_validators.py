"""Тесты для валидаторов пользователей."""
import pytest
from pydantic import ValidationError

from app.models.user import UserRole
from app.schemas.user import UserCreate, UserCreateByAdmin, UserUpdate
from app.schemas.validators import (
    validate_password,
    validate_phone,
    validate_role,
    validate_tg_id,
)


class TestPhoneValidator:
    """Тесты валидатора телефона."""

    def test_valid_phone(self) -> None:
        """Тест валидации корректного телефона."""
        valid_phones = [
            '+79123456789',
            '+79999999999',
            '+70000000000',
        ]
        for phone in valid_phones:
            result = validate_phone(phone)
            assert result == phone

    def test_invalid_phone_format(self) -> None:
        """Тест валидации некорректного формата телефона."""
        invalid_phones = [
            '89123456789',  # без +7
            '+7912345678',  # меньше 11 цифр
            '+791234567890',  # больше 11 цифр
            '+7 912 345 67 89',  # пробелы
            '79123456789',  # без +
            '+8123456789',  # неверный код
            'phone',  # текст
        ]
        for phone in invalid_phones:
            with pytest.raises(
                ValueError,
                match='Телефон должен быть в формате',
            ):
                validate_phone(phone)

    def test_phone_none(self) -> None:
        """Тест валидации None для телефона."""
        result = validate_phone(None)
        assert result is None

    def test_phone_empty_string(self) -> None:
        """Тест валидации пустой строки для телефона."""
        result = validate_phone('')
        assert result is None

    def test_phone_whitespace(self) -> None:
        """Тест валидации строки с пробелами для телефона."""
        result = validate_phone('   ')
        assert result is None


class TestTgIdValidator:
    """Тесты валидатора Telegram ID."""

    def test_valid_tg_id(self) -> None:
        """Тест валидации корректного Telegram ID."""
        valid_ids = ['123456789', '1', '999999999999']
        for tg_id in valid_ids:
            result = validate_tg_id(tg_id)
            assert result == tg_id

    def test_invalid_tg_id_non_numeric(self) -> None:
        """Тест валидации некорректного Telegram ID (не цифры)."""
        invalid_ids = ['abc', '123abc', 'tg123', '12.34']
        for tg_id in invalid_ids:
            with pytest.raises(
                ValueError,
                match='должен содержать только цифры',
            ):
                validate_tg_id(tg_id)

    def test_invalid_tg_id_negative(self) -> None:
        """Тест валидации отрицательного Telegram ID."""
        # Отрицательное число не пройдет isdigit(), поэтому ошибка будет другая
        with pytest.raises(
            ValueError,
            match='должен содержать только цифры',
        ):
            validate_tg_id('-123')

    def test_invalid_tg_id_zero(self) -> None:
        """Тест валидации нулевого Telegram ID."""
        with pytest.raises(
            ValueError,
            match='должен быть положительным числом',
        ):
            validate_tg_id('0')

    def test_tg_id_none(self) -> None:
        """Тест валидации None для Telegram ID."""
        result = validate_tg_id(None)
        assert result is None

    def test_tg_id_empty_string(self) -> None:
        """Тест валидации пустой строки для Telegram ID."""
        result = validate_tg_id('')
        assert result is None


class TestPasswordValidator:
    """Тесты валидатора пароля."""

    def test_valid_password(self) -> None:
        """Тест валидации корректного пароля."""
        valid_passwords = [
            'Password1',
            'Abcdefg1',
            'MyPass123',
            'SecureP@ss1',
        ]
        for password in valid_passwords:
            result = validate_password(password)
            assert result == password

    def test_password_too_short(self) -> None:
        """Тест валидации слишком короткого пароля."""
        with pytest.raises(ValueError, match='минимум 8 символов'):
            validate_password('Pass1')

    def test_password_no_uppercase(self) -> None:
        """Тест валидации пароля без заглавной буквы."""
        with pytest.raises(ValueError, match='минимум одну заглавную букву'):
            validate_password('password123')

    def test_password_no_lowercase(self) -> None:
        """Тест валидации пароля без строчной буквы."""
        with pytest.raises(ValueError, match='минимум одну строчную букву'):
            validate_password('PASSWORD123')

    def test_password_no_digit(self) -> None:
        """Тест валидации пароля без цифры."""
        with pytest.raises(ValueError, match='минимум одну цифру'):
            validate_password('PasswordOnly')


class TestRoleValidator:
    """Тесты валидатора роли."""

    def test_valid_roles(self) -> None:
        """Тест валидации корректных ролей."""
        valid_roles = [
            UserRole.USER,
            UserRole.MANAGER,
            UserRole.ADMIN,
        ]
        for role in valid_roles:
            result = validate_role(role)
            assert result == role

    def test_invalid_role(self) -> None:
        """Тест валидации некорректной роли."""
        invalid_roles = [3, 4, -1, 999]
        for role in invalid_roles:
            with pytest.raises(ValueError, match='Роль должна быть'):
                validate_role(role)

    def test_role_none(self) -> None:
        """Тест валидации None для роли."""
        result = validate_role(None)
        assert result is None


class TestUserCreateSchema:
    """Тесты схемы создания пользователя."""

    def test_valid_user_create_with_email(self) -> None:
        """Тест создания пользователя с email."""
        user_data = {
            'username': 'testuser',
            'email': 'user@example.com',
            'password': 'TestPass123',
        }
        user = UserCreate(**user_data)
        assert user.username == 'testuser'
        assert user.email == 'user@example.com'
        assert user.password == 'TestPass123'

    def test_valid_user_create_with_phone(self) -> None:
        """Тест создания пользователя с телефоном."""
        user_data = {
            'username': 'testuser',
            'phone': '+79123456789',
            'password': 'TestPass123',
        }
        user = UserCreate(**user_data)
        assert user.username == 'testuser'
        assert user.phone == '+79123456789'
        assert user.password == 'TestPass123'

    def test_user_create_without_email_and_phone(self) -> None:
        """Тест создания пользователя без email и телефона."""
        user_data = {
            'username': 'testuser',
            'password': 'TestPass123',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)
        assert 'Необходимо указать email или phone' in str(exc_info.value)

    def test_user_create_email_in_password(self) -> None:
        """Тест создания пользователя с email в пароле."""
        user_data = {
            'username': 'testuser',
            'email': 'alexander@example.com',
            # Содержит локальную часть > 4 символов
            'password': 'Alexander123!',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)
        # Проверяем что ошибка связана с email в пароле
        error_str = str(exc_info.value)
        assert ('email' in error_str.lower() or
                'Пароль не должен содержать email' in error_str)

    def test_user_create_invalid_phone(self) -> None:
        """Тест создания пользователя с некорректным телефоном."""
        user_data = {
            'username': 'testuser',
            'phone': '89123456789',
            'password': 'TestPass123',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)
        assert 'Телефон должен быть в формате' in str(exc_info.value)

    def test_user_create_invalid_tg_id(self) -> None:
        """Тест создания пользователя с некорректным Telegram ID."""
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'tg_id': 'invalid',
            'password': 'TestPass123',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)
        assert 'Telegram ID должен содержать только цифры' in str(
            exc_info.value,
        )


class TestUserCreateByAdminSchema:
    """Тесты схемы создания пользователя администратором."""

    def test_valid_user_create_by_admin(self) -> None:
        """Тест создания пользователя администратором с ролью."""
        user_data = {
            'username': 'testuser',
            'email': 'user@example.com',
            'password': 'TestPass123',
            'role': UserRole.MANAGER,
        }
        user = UserCreateByAdmin(**user_data)
        assert user.role == UserRole.MANAGER

    def test_user_create_by_admin_default_role(self) -> None:
        """Тест создания пользователя с ролью по умолчанию."""
        user_data = {
            'username': 'testuser',
            'email': 'user@example.com',
            'password': 'TestPass123',
        }
        user = UserCreateByAdmin(**user_data)
        assert user.role == UserRole.USER

    def test_user_create_by_admin_invalid_role(self) -> None:
        """Тест создания пользователя с некорректной ролью."""
        user_data = {
            'username': 'testuser',
            'email': 'user@example.com',
            'password': 'TestPass123',
            'role': 999,
        }
        with pytest.raises(ValidationError) as exc_info:
            UserCreateByAdmin(**user_data)
        assert 'Роль должна быть' in str(exc_info.value)


class TestUserUpdateSchema:
    """Тесты схемы обновления пользователя."""

    def test_valid_user_update(self) -> None:
        """Тест обновления пользователя."""
        user_data = {
            'username': 'newusername',
            'email': 'newemail@example.com',
        }
        user = UserUpdate(**user_data)
        assert user.username == 'newusername'
        assert user.email == 'newemail@example.com'

    def test_user_update_password(self) -> None:
        """Тест обновления пароля."""
        user_data = {
            'password': 'NewPass123',
        }
        user = UserUpdate(**user_data)
        assert user.password == 'NewPass123'

    def test_user_update_invalid_password(self) -> None:
        """Тест обновления с некорректным паролем."""
        user_data = {
            'password': 'weak',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserUpdate(**user_data)
        assert 'минимум 8 символов' in str(exc_info.value)

    def test_user_update_invalid_phone(self) -> None:
        """Тест обновления с некорректным телефоном."""
        user_data = {
            'phone': '89123456789',
        }
        with pytest.raises(ValidationError) as exc_info:
            UserUpdate(**user_data)
        assert 'Телефон должен быть в формате' in str(exc_info.value)
