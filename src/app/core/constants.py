from app.core.config import settings


class Constants:
    """Класс для хранения констант проекта."""

    AUTH_PREFIX = '/auth'
    AUTH_TAGS = ('auth',)
    BOOKING_PREFIX = '/booking'
    BOOKING_TAGS = ('booking',)
    REGISTER_PREFIX = '/auth'
    USERS_PREFIX = '/users'
    USERS_TAGS = ('users',)
    MEDIA_PREFIX = '/media'
    MEDIA_TAGS = ('media',)
    ACTIONS_PREFIX = '/actions'
    ACTIONS_TAGS = ('actions',)
    DISHES_PREFIX = '/dishes'
    DISHES_TAGS = ('dishes',)
    TABLES_PREFIX = '/cafe'
    TABLES_TAGS = ('tables',)
    TIMESLOT_PREFIX = '/cafe'
    TIMESLOT_TAGS = ('timeslots',)
    JWT_TOKEN_URL = '/auth/login'
    JWT_AUTH_BACKEND_NAME = 'jwt'
    CAFES_PREFIX = '/cafes'
    CAFES_TAGS = ('cafes',)
    NAME_MIN_LEN = 1
    NAME_MAX_LEN = 50
    NOTE_MIN_LENGTH = 1
    NOTE_MAX_LENGTH = 255
    STRING_LEN = 120
    DESCRIPTION_LEN = 1000
    MIN_SEAT_NUMBER = 1
    MAX_SEAT_NUMBER = 150
    MIN_GUEST_NUMBER = 1
    MAX_GUEST_NUMBER = 1000
    NOTE_MAX_LENGTH = 500

    # Pagination constants
    PAGINATION_DEFAULT_SKIP = 0
    PAGINATION_DEFAULT_LIMIT = 100
    PAGINATION_MIN_SKIP = 0
    PAGINATION_MIN_LIMIT = 1
    PAGINATION_MAX_LIMIT = 1000

    # HTTP Status Codes
    HTTP_200_OK = 200
    HTTP_201_CREATED = 201
    HTTP_400_BAD_REQUEST = 400
    HTTP_401_UNAUTHORIZED = 401
    HTTP_403_FORBIDDEN = 403
    HTTP_404_NOT_FOUND = 404
    HTTP_422_UNPROCESSABLE_ENTITY = 422
    HTTP_500_INTERNAL_SERVER_ERROR = 500

    # Media constants
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    ALLOWED_CONTENT_TYPES = [
        'image/jpeg',
        'image/png',
        'image/gif',
        'image/webp',
    ]
    ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    MEDIA_DIR = 'media'
    FILE_PATH_LEN = 500

    # ClamAV settings
    CLAMAV_HOST = 'localhost'
    CLAMAV_PORT = 3310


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
    MEDIA_WITH_ID_NOT_FOUND_MSG = 'Медиафайл с id {media_id} не найден'
    MEDIA_FILE_NOT_FOUND_MSG = 'Файл медиа не найден на сервере'
    INVALID_FILE_TYPE_MSG = 'Недопустимый тип файла. Разрешены JPG и PNG'
    FILE_TOO_LARGE_MSG = 'Файл слишком большой. Максимальный размер - 5MB'
    FILE_SAVE_ERROR_MSG = 'Ошибка при сохранении файла'
    IMAGE_PROCESSING_ERROR_MSG = 'Ошибка обработки изображения'

    # Actions messages
    ACTION_NOT_FOUND_MSG = 'Акция не найдена'
    ACTION_NOT_AVAILABLE_MSG = 'Акция недоступна'
    ACTION_DELETED_MSG = 'Акция успешно удалена'
    ACTION_PHOTO_ALREADY_USED_MSG = 'Это фото уже используется в другой акции'
    VALIDATION_ERROR_MSG = 'Ошибка валидации данных'
    UNAUTHORIZED_ACCESS_MSG = 'Неавторизованный доступ'

    # Dishes messages
    DISH_NOT_FOUND_MSG = 'Блюдо не найдено'
    DISH_NOT_AVAILABLE_MSG = 'Блюдо недоступно'
    DISH_DELETED_MSG = 'Блюдо успешно удалено'
    # Cafe messages
    CAFE_ACCESS_DENIED_MSG = 'Доступ к этому кафе запрещён'

    # Tables messages
    TABLE_NOT_FOUND_MSG = 'Стол не найден'
    TABLE_CREATED_MSG = 'Стол успешно создан'
    TABLE_UPDATED_MSG = 'Стол успешно обновлен'
    TABLE_DELETED_MSG = 'Стол успешно удален'
    CAFE_NOT_FOUND_MSG = 'Кафе не найдено'
    SEATS_POSITIVE_ERROR_MSG = 'Количество мест должно быть больше 0'
    TABLE_DEACTIVATED_MSG = 'Стол деактивирован'
    ACCESS_DENIED_MSG = 'Доступ запрещен'

    # Booking messages
    BOOKING_NOT_FOUND_MSG = 'Бронирование не найдено'
    BOOKING_ACCESS_DENIED_MSG = 'Доступ к этому бронированию запрещен'
    BOOKING_FORBIDDEN_CAFE_MSG = 'Доступ к бронированиям этого кафе запрещен'
    CANNOT_MODIFY_PAST_BOOKING_MSG = (
        'Нельзя изменить прошедшее, отмененное или активное бронирование'
    )
    BOOKING_OVERLAP_MSG = (
        'Изменение приведет к пересечению с другим вашим бронированием'
    )
    CREATE_BOOKING_ERROR_MSG = 'Не удалось получить созданное бронирование.'
    UPDATE_BOOKING_ERROR_MSG = 'Не удалось получить обновленное бронирование.'

    # Booking CRUD messages
    BOOKING_OVERLAP_USER_MSG = 'У вас уже есть бронирование на это время.'
    TABLES_NOT_FOUND_OR_WRONG_CAFE_MSG = (
        'Один или несколько выбранных столов не найдены '
        'или принадлежат другому кафе.'
    )
    SLOTS_NOT_FOUND_OR_WRONG_CAFE_MSG = (
        'Один или несколько выбранных слотов не найдены или '
        'принадлежат другому кафе.'
    )
    BOOKING_NO_TABLES_SELECTED_MSG = 'Необходимо выбрать хотя бы один стол.'
    BOOKING_TABLES_NOT_FOUND_MSG = (
        'Один или несколько'
        'выбранных столов не найдены.'
    )
    BOOKING_GUESTS_EXCEED_CAPACITY_MSG = (
        'Количество гостей ({guest_number}) превышает '
        'общую вместимость выбранных столов ({total_seats}).'
    )
    TABLES_MUST_BELONG_TO_CAFE_MSG = (
        'Выбранные столы должны принадлежать указанному кафе.'
    )

    # Timeslot messages
    INVALID_CAFE_ID_MSG = 'ID кафе должен быть >= 0'
    INVALID_TIME_MSG = (
        'end_time должно быть больше start_time. Так же не должно быть'
        ' пересечений с другим временными слотами.'
    )
    INVALID_DESCRIPTION_LEN_MSG = (
        'Длина описания не может превышать '
        f'{Constants.DESCRIPTION_LEN} символов.'
    )
    CAFE_NOT_EXISTS = 'Кафе с указанным ID не существует.'
    INVALID_CAFE_ID_IN_SCHEMA = 'Укажите верный ID кафе: '
    TIMESLOT_NOT_EXISTS = 'Слота с указанным ID не существует.'
    TIMESLOT_INVALID_CAFE = 'Данный слот прикреплен к другому кафе.'

    # Media security messages
    VIRUS_DETECTED_MSG = "Обнаружен вирус в загружаемом файле"
    INVALID_FILE_EXTENSION_MSG = "Неподдерживаемое расширение файла"
    ANTIVIRUS_UNAVAILABLE_MSG = "Сервис проверки файлов временно недоступен"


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

    # Dishes descriptions
    GET_DISHES_SUMMARY = 'Получить список блюд'
    GET_DISHES_DESCRIPTION = (
        'Получение списка блюд. Для администраторов и менеджеров - все блюда,'
        ' для пользователей - только активные.'
    )
    CREATE_DISH_SUMMARY = 'Создать новое блюдо'
    CREATE_DISH_DESCRIPTION = (
        'Создает новое блюдо. Только для администраторов и менеджеров.'
    )
    GET_DISH_BY_ID_SUMMARY = 'Получить информацию о блюде по ID'
    GET_DISH_BY_ID_DESCRIPTION = (
        'Получение информации о блюде по его ID. Для администраторов и '
        'менеджеров - все блюда, для пользователей - только активные.'
    )
    UPDATE_DISH_SUMMARY = 'Обновить информацию о блюде'
    UPDATE_DISH_DESCRIPTION = (
        'Обновление информации о блюде по его ID. '
        'Только для администраторов и менеджеров.'
    )
    # Tables descriptions
    GET_TABLES_SUMMARY = 'Получить список столов кафе'
    GET_TABLES_DESCRIPTION = (
        'Получение списка столов кафе. '
        'Для администраторов и менеджеров - все столы, '
        'для пользователей - только активные.'
    )
    CREATE_TABLE_SUMMARY = 'Создать стол в кафе'
    CREATE_TABLE_DESCRIPTION = (
        'Создание нового стола в кафе. '
        'Только для администраторов и менеджеров.'
    )
    GET_TABLE_BY_ID_SUMMARY = 'Получить стол кафе'
    GET_TABLE_BY_ID_DESCRIPTION = (
        'Получение информации о столе по ID в рамках кафе. '
        'Пользователи видят только активные столы.'
    )
    UPDATE_TABLE_SUMMARY = 'Обновить стол кафе'
    UPDATE_TABLE_DESCRIPTION = (
        'Обновление параметров стола (количество мест, описание, активность). '
        'Только для администраторов и менеджеров.'
    )
    DELETE_TABLE_SUMMARY = 'Удалить стол кафе'
    DELETE_TABLE_DESCRIPTION = (
        'Удаление стола. '
        'По умолчанию выполняется деактивация (is_active=false). '
        'Только для администраторов и менеджеров.'
    )
    TABLE_SHOW_ALL_DESCRIPTION = (
        'Показывать все столы (включая неактивные) — '
        'только для администраторов и менеджеров.'
    )

    # Исправить DELETE_ACTION_DESCRIPTION (убрать разрыв строки):
    DELETE_ACTION_DESCRIPTION = (
        'Удаление акции. Только для администраторов и менеджеров.'
    )

    # Booking descriptions
    GET_ALL_BOOKINGS_SUMMARY = 'Получение списка бронирований'
    GET_ALL_BOOKINGS_DESCRIPTION = (
        'Получение списка бронирований. '
        'Пользователи видят только свои активные бронирования. '
        'Менеджеры видят бронирования только в своих кафе. '
        'Администраторы видят все бронирования.'
    )
    CREATE_BOOKING_SUMMARY = 'Создание нового бронирования'
    GET_BOOKING_BY_ID_SUMMARY = 'Получение бронирования по ID'
    UPDATE_BOOKING_SUMMARY = 'Обновление бронирования по ID'

    # Query descriptions for booking
    BOOKING_SHOW_ALL_DESCRIPTION = (
        'Показывать все бронирования (только для админов/менеджеров)'
    )
    BOOKING_USER_ID_DESCRIPTION = (
        'ID пользователя для фильтрации (только для админов/менеджеров)'
    )
    # Cafes descriptions and messages
    GET_CAFES = 'Получить список кафе'
    CREATE_CAFE = 'Создать новое кафе'
    CREATE_CAFE_DESCRIPTION = 'Создает новое кафе. Только для администраторов.'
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
    CAFE_SHOW_ALL_DESCRIPTION = 'Показывать все кафе'
    DELETE_CAFE_ERROR = 'Возникла ошибка при удалении кафе'

    # Timeslots descriptions
    GET_SLOT_SUMMARY = 'Информация о временном слоте в кафе по его ID'
    GET_SLOT_DESCRIPTION = (
        'Получение информации о временном слоте в кафе по его ID. '
        'Для администраторов и менеджеров - все столы, для пользователей '
        '- только активные.'
    )
    GET_SLOTS_SUMMARY = 'Список временных слотов в кафе'
    GET_SLOTS_DESCRIPTION = (
        'Получение списка доступных для бронирования временных слотов в кафе. '
        'Для администраторов и менеджеров - все столы (с возможностью выбора),'
        ' для пользователей - только активные.'
    )
    CREATE_SLOT_SUMMARY = 'Новый временной слот в кафе'
    CREATE_SLOT_DESCRIPTION = (
        'Создание нового временного слота в кафе. '
        'Только для администраторов и менеджеров.'
    )
    UPDATE_SLOT_SUMMARY = (
        'Обновление информации о временом слоте в кафе по его ID'
    )
    UPDATE_SLOT_DESCRIPTION = (
        'Обновление информации о временом слоте в кафе по его ID. Только для '
        'администраторов и менеджеров.'
    )
