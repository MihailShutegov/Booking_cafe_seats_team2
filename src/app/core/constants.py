from app.core.config import settings


class Constants:
    AUTH_PREFIX = '/auth'
    AUTH_TAGS = ('auth',)
    REGISTER_PREFIX = '/auth'
    USERS_PREFIX = '/users'
    USERS_TAGS = ('users',)
    JWT_TOKEN_URL = '/auth/login'
    JWT_AUTH_BACKEND_NAME = 'jwt'
    NAME_MIN_LEN = 1
    NAME_MAX_LEN = 50
    STRING_LEN = 120
    DESCRIPTION_LEN = 1000
    MIN_SEAT_NUMBER = 1
    MAX_SEAT_NUMBER = 150
    MIN_GUEST_NUMBER = 1
    MAX_GUEST_NUMBER = 1000

    # HTTP Status Codes
    HTTP_400_BAD_REQUEST = 400
    HTTP_401_UNAUTHORIZED = 401
    HTTP_403_FORBIDDEN = 403
    HTTP_404_NOT_FOUND = 404


class Messages:
    PASSWORD_TOO_SHORT = (
        f'Password must be not less {settings.user_password_min_len}'
    )
    EMAIL_IN_PASSWORD = 'Password should`t contain email'
    USER_REGISTERED = 'User registered: '

    # Error messages
    INSUFFICIENT_PERMISSIONS_MSG = (
        'Недостаточно прав. Требуется роль администратора или '
        'суперпользователя.'
    )
    CANNOT_DELETE_SELF_MSG = 'Нельзя удалить самого себя'
    USER_NOT_FOUND_MSG = 'Пользователь не найден'
    INVALID_OLD_PASSWORD_MSG = 'Неверный текущий пароль'
    PASSWORD_CHANGED_SUCCESS_MSG = 'Пароль успешно изменен'
    RESET_PASSWORD_SUCCESS_MSG = 'Новый пароль отправлен на email'
    EMAIL_NOT_FOUND_MSG = 'Пользователь с указанным email не найден'
    EMAIL_SEND_ERROR_MSG = 'Ошибка отправки email'
    INVALID_USERNAME_OR_PASSWORD_MSG = 'Неверное имя пользователя или пароль'
    INSUFFICIENT_PERMISSIONS_CREATE_MSG = (
        'Недостаточно прав для создания пользователей'
    )
    EMAIL_ALREADY_EXISTS_MSG = 'Email уже используется другим пользователем'


class Descriptions:
    # Query descriptions
    SKIP_DESCRIPTION = 'Количество записей для пропуска'
    LIMIT_DESCRIPTION = 'Максимальное количество записей'

    # Endpoint summaries and descriptions
    GET_ALL_USERS_SUMMARY = 'Получить всех пользователей'
    GET_ALL_USERS_DESCRIPTION = (
        'Получить список всех пользователей. Доступно только '
        'администраторам и суперпользователям.'
    )
    DELETE_USER_SUMMARY = 'Удалить пользователя'
    DELETE_USER_DESCRIPTION = (
        'Удалить пользователя по ID. Доступно только суперпользователям.'
    )
    CHANGE_PASSWORD_SUMMARY = 'Изменить пароль'
    CHANGE_PASSWORD_DESCRIPTION = (
        'Изменить пароль текущего пользователя. Требуется указать '
        'текущий пароль для подтверждения.'
    )

    LOGOUT_SUMMARY = 'Выход из системы'
    LOGOUT_DESCRIPTION = (
        'Завершение сессии пользователя. Инвалидирует текущий токен.'
    )
