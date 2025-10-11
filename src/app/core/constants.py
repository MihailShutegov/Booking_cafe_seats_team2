from app.core.config import settings


class Constants:
    """Класс для хранения констант проекта."""

    AUTH_PREFIX = '/auth'
    AUTH_TAGS = ('auth',)
    REGISTER_PREFIX = '/auth'
    USERS_PREFIX = '/users'
    USERS_TAGS = ('users',)
    MEDIA_PREFIX = '/media'
    MEDIA_TAGS = ('media',)
    ACTIONS_PREFIX = '/actions'
    ACTIONS_TAGS = ('actions',)
    JWT_TOKEN_URL = '/auth/login'
    JWT_AUTH_BACKEND_NAME = 'jwt'
    CAFES_PREFIX = '/cafes'
    CAFES_TAGS = ('cafes',)
    NAME_MIN_LEN = 1
    NAME_MAX_LEN = 50
    STRING_LEN = 120
    DESCRIPTION_LEN = 1000
    MIN_SEAT_NUMBER = 1
    MAX_SEAT_NUMBER = 150
    MIN_GUEST_NUMBER = 1
    MAX_GUEST_NUMBER = 1000
    NOTE_MAX_LENGTH = 500

    # HTTP Status Codes
    HTTP_200_OK = 200
    HTTP_400_BAD_REQUEST = 400
    HTTP_401_UNAUTHORIZED = 401
    HTTP_403_FORBIDDEN = 403
    HTTP_404_NOT_FOUND = 404
    HTTP_422_UNPROCESSABLE_ENTITY = 422

    # Media constants
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    ALLOWED_CONTENT_TYPES = ['image/jpeg', 'image/png', 'image/jpg']
    MEDIA_DIR = 'media'
    FILE_PATH_LEN = 500


class Messages:
    """Класс для хранения текстовых сообщений проекта."""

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
    LOGOUT_SUCCESS_MSG = 'Вы успешно вышли из системы'

    # Media messages
    MEDIA_NOT_FOUND_MSG = 'Медиафайл не найден'
    MEDIA_FILE_NOT_FOUND_MSG = 'Файл медиа не найден на сервере'
    INVALID_FILE_TYPE_MSG = 'Недопустимый тип файла. Разрешены JPG и PNG'
    FILE_TOO_LARGE_MSG = 'Файл слишком большой. Максимальный размер - 5MB'
    FILE_SAVE_ERROR_MSG = 'Ошибка при сохранении файла'
    IMAGE_PROCESSING_ERROR_MSG = 'Ошибка обработки изображения'

    # Actions messages
    ACTION_NOT_FOUND_MSG = 'Акция не найдена'
    ACTION_NOT_AVAILABLE_MSG = 'Акция недоступна'
    ACTION_DELETED_MSG = 'Акция успешно удалена'
    VALIDATION_ERROR_MSG = 'Ошибка валидации данных'
    UNAUTHORIZED_ACCESS_MSG = 'Неавторизованный доступ'


class Descriptions:
    """Класс для хранения описаний API эндпоинтов и параметров."""

    # Query descriptions
    SKIP_DESCRIPTION = 'Количество записей для пропуска'
    LIMIT_DESCRIPTION = 'Максимальное количество записей'
    SHOW_ALL_DESCRIPTION = 'Показывать все акции?'
    CAFE_ID_DESCRIPTION = 'ID кафе'

    # Endpoint summaries and descriptions
    # Auth endpoints
    LOGIN_SUMMARY = 'Логин по email или phone'
    LOGIN_DESCRIPTION = (
        'Аутентификация пользователя по email или phone и паролю.'
    )
    LOGOUT_SUMMARY = 'Выход из системы'
    LOGOUT_DESCRIPTION = (
        'Завершение сессии пользователя. Инвалидирует текущий токен.'
    )

    # User endpoints
    GET_CURRENT_USER_SUMMARY = 'Получить данные текущего пользователя'
    GET_CURRENT_USER_DESCRIPTION = (
        'Получить данные текущего авторизованного пользователя.'
    )
    UPDATE_CURRENT_USER_SUMMARY = 'Обновить данные текущего пользователя'
    UPDATE_CURRENT_USER_DESCRIPTION = (
        'Обновить данные текущего авторизованного пользователя.'
    )
    GET_ALL_USERS_SUMMARY = 'Получить всех пользователей'
    GET_ALL_USERS_DESCRIPTION = (
        'Получить список всех пользователей. '
        'Доступно администраторам и менеджерам.'
    )
    CREATE_USER_SUMMARY = 'Создать пользователя'
    CREATE_USER_DESCRIPTION = (
        'Создать нового пользователя. '
        'Для неавторизованных: создает USER. '
        'Для админ/менеджер: создает с любой ролью.'
    )
    GET_USER_BY_ID_SUMMARY = 'Получить пользователя по ID'
    GET_USER_BY_ID_DESCRIPTION = (
        'Получить данные пользователя по ID. '
        'Доступно администраторам и менеджерам.'
    )
    UPDATE_USER_BY_ID_SUMMARY = 'Обновить пользователя по ID'
    UPDATE_USER_BY_ID_DESCRIPTION = (
        'Обновить данные пользователя по ID. '
        'Доступно администраторам и менеджерам.'
    )
    DELETE_USER_SUMMARY = 'Удалить пользователя'
    DELETE_USER_DESCRIPTION = (
        'Деактивировать пользователя по ID. '
        'Устанавливает is_active=False. '
        'Доступно только администраторам.'
    )
    CHANGE_PASSWORD_SUMMARY = 'Изменить пароль'
    CHANGE_PASSWORD_DESCRIPTION = (
        'Изменить пароль текущего пользователя. Требуется указать '
        'текущий пароль для подтверждения.'
    )

    # Media descriptions
    GET_MEDIA_SUMMARY = 'Получить медиафайл'
    GET_MEDIA_DESCRIPTION = 'Возвращает изображение в бинарном формате'
    UPLOAD_MEDIA_SUMMARY = 'Загрузить медиафайл'
    UPLOAD_MEDIA_DESCRIPTION = (
        'Загрузка изображения на сервер. Поддерживаются форматы jpg, png. '
        'Размер файла не более 5Мб. Только для администраторов и менеджеров.'
    )

    # Actions descriptions
    GET_ACTIONS_SUMMARY = 'Получить список акций'
    GET_ACTIONS_DESCRIPTION = (
        'Получение списка акций. Для администраторов и менеджеров - все акции,'
        ' для пользователей - только активные.'
    )
    CREATE_ACTION_SUMMARY = 'Создать новую акцию'
    CREATE_ACTION_DESCRIPTION = (
        'Создает новую акцию. Только для администраторов и менеджеров.'
    )
    GET_ACTION_BY_ID_SUMMARY = 'Получить информацию об акции по ID'
    GET_ACTION_BY_ID_DESCRIPTION = (
        'Получение информации об акции по ее ID. Для администраторов и '
        'менеджеров - все акции, для пользователей - только активные.'
    )
    UPDATE_ACTION_SUMMARY = 'Обновить информацию об акции'
    UPDATE_ACTION_DESCRIPTION = (
        'Обновление информации об акции по ее ID. '
        'Только для администраторов и менеджеров.'
    )
    DELETE_ACTION_SUMMARY = 'Удалить акцию'
    DELETE_ACTION_DESCRIPTION = 'Удаление акции. Только для '
    'администраторов и менеджеров.'

# Cafes descriptions and messages
    GET_CAFES = 'Получить список кафе'
    CREATE_CAFE = 'Создать новое кафе'
    CREATE_CAFE_DESCRIPTION = (
        'Создает новое кафе. Только для администраторов.'
    )
    UPDATE_CAFE_SUMMARY = 'Обновить информацию о кафе'
    UPDATE_CAFE_DESCRIPTION = (
        'Обновление информации о кафе по его ID. '
        'Только для администраторов и менеджеров.'
    )
    DELETE_CAFE_DESCRIPTION = 'Удаление кафе. Только для '
    'администраторов.'
    GET_CAFE_BY_ID_SUMMARY = 'Получить информацию о кафе по ID'
    GET_CAFE_BY_ID_DESCRIPTION = (
        'Получение информации о кафе по ID. Для администраторов и '
        'менеджеров - все кафе, для пользователей - только активные.'
    )
    DELETE_CAFE_SUMMARY = 'Удалить кафе'
    DELETE_CAFE_DESCRIPTION = 'Удаление кафе. Только для '
    'администраторов.'
    CAFE_NOT_FOUND_MSG = 'Кафе не найдено'
    CAFE_DELETED_MSG = 'Кафе успешно удалено'