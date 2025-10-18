"""Конфигурация и фикстуры для тестов."""

import asyncio
import os

# Загружаем переменные окружения из infra/.env если есть
from datetime import time
from pathlib import Path
from typing import Any, AsyncGenerator, Generator

import pytest
import pytest_asyncio
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

env_path = Path(__file__).parent.parent / 'infra' / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Устанавливаем тестовые значения по умолчанию если не указаны
os.environ.setdefault('POSTGRES_HOST', 'localhost')
os.environ.setdefault('POSTGRES_PORT', '5432')
os.environ.setdefault('POSTGRES_USER', 'postgres')
os.environ.setdefault('POSTGRES_PASSWORD', 'postgres')
os.environ.setdefault('POSTGRES_DB', 'booking_cafe_test')
os.environ.setdefault('SECRET', 'test_secret_key')

# Импорты из app должны быть после установки переменных окружения
from app.core.config import settings  # noqa: E402
from app.core.db import Base, get_async_session  # noqa: E402
from app.core.user import get_user_manager  # noqa: E402
from app.main import app  # noqa: E402
from app.models.action import Action  # noqa: E402
from app.models.cafe import Cafe  # noqa: E402
from app.models.media import Media  # noqa: E402
from app.models.time_slot import TimeSlot  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.schemas.user import UserCreateByAdmin  # noqa: E402

# Тестовая база данных
# Проверяем, не заканчивается ли имя БД уже на _test
test_db_name = settings.postgres_db
if not test_db_name.endswith('_test'):
    test_db_name = f'{test_db_name}_test'

TEST_DATABASE_URL = (
    f'postgresql+asyncpg://{settings.postgres_user}:'
    f'{settings.postgres_password}@'
    f'{settings.postgres_host}:{settings.postgres_port}/'
    f'{test_db_name}'
)

# Создаем engine для тестовой БД
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool,
)

# Создаем фабрику сессий
TestingSessionLocal = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope='session')
def event_loop() -> Generator:
    """Создает event loop для сессии тестов."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope='function')
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Создает чистую тестовую БД для каждого теста."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture(scope='function')
async def client(
    db_session: AsyncSession,
) -> AsyncGenerator[AsyncClient, None]:
    """Создает тестовый HTTP клиент."""

    async def override_get_async_session() -> AsyncGenerator[
        AsyncSession, None,
    ]:
        yield db_session

    app.dependency_overrides[get_async_session] = override_get_async_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test',
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def override_get_async_session_dependency(
    db_session: AsyncSession,
) -> AsyncGenerator[None, None]:
    """Переопределяет зависимость для тестовой БД."""

    async def _override() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_async_session] = _override
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def user_manager(db_session: AsyncSession) -> AsyncGenerator[Any, None]:
    """Создает user_manager для тестов."""
    from app.core.user import get_user_db  # noqa: E402

    async for user_db in get_user_db(db_session):
        async for manager in get_user_manager(user_db):
            yield manager


@pytest_asyncio.fixture
async def regular_user(
    db_session: AsyncSession,
    user_manager: Any,
) -> User:
    """Создает обычного пользователя для тестов."""
    user_data = UserCreateByAdmin(
        username='testuser',
        email='testuser@example.com',
        phone='+79111111111',
        password='TestPass123',
        role=UserRole.USER,
    )

    user = User(
        username=user_data.username,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=user_manager.password_helper.hash(user_data.password),
        role=UserRole.USER,
        is_active=True,
        is_superuser=False,
        is_verified=False,
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def manager_user(
    db_session: AsyncSession,
    user_manager: Any,
) -> User:
    """Создает пользователя-менеджера для тестов."""
    user_data = UserCreateByAdmin(
        username='testmanager',
        email='testmanager@example.com',
        phone='+79222222222',
        password='TestPass123',
        role=UserRole.MANAGER,
    )

    user = User(
        username=user_data.username,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=user_manager.password_helper.hash(user_data.password),
        role=UserRole.MANAGER,
        is_active=True,
        is_superuser=False,
        is_verified=False,
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def admin_user(
    db_session: AsyncSession,
    user_manager: Any,
) -> User:
    """Создает пользователя-администратора для тестов."""
    user_data = UserCreateByAdmin(
        username='testadmin',
        email='testadmin@example.com',
        phone='+79333333333',
        password='TestPass123',
        role=UserRole.ADMIN,
    )

    user = User(
        username=user_data.username,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=user_manager.password_helper.hash(user_data.password),
        role=UserRole.ADMIN,
        is_active=True,
        is_superuser=False,
        is_verified=False,
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers_regular(
    client: AsyncClient,
    regular_user: User,
) -> dict[str, str]:
    """Получает токен авторизации для обычного пользователя."""
    response = await client.post(
        '/auth/login',
        data={
            'username': regular_user.email,
            'password': 'TestPass123',
        },
    )
    token = response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest_asyncio.fixture
async def auth_headers_manager(
    client: AsyncClient,
    manager_user: User,
) -> dict[str, str]:
    """Получает токен авторизации для менеджера."""
    response = await client.post(
        '/auth/login',
        data={
            'username': manager_user.email,
            'password': 'TestPass123',
        },
    )
    token = response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest_asyncio.fixture
async def auth_headers_admin(
    client: AsyncClient,
    admin_user: User,
) -> dict[str, str]:
    """Получает токен авторизации для администратора."""
    response = await client.post(
        '/auth/login',
        data={
            'username': admin_user.email,
            'password': 'TestPass123',
        },
    )
    token = response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}


# Фикстуры для тестовых данных акций и медиа
@pytest_asyncio.fixture
async def test_action(db_session: AsyncSession) -> Action:
    """Создает тестовую акцию."""
    action = Action(
        description='Тестовая акция скидка 20% на все блюда',
        cafes=[],
    )

    db_session.add(action)
    await db_session.commit()
    await db_session.refresh(action)
    return action


@pytest_asyncio.fixture
async def test_media(db_session: AsyncSession) -> Media:
    """Создает тестовый медиафайл."""
    media = Media(
        image_path='/media/test_image.jpg',
    )

    db_session.add(media)
    await db_session.commit()
    await db_session.refresh(media)
    return media


@pytest_asyncio.fixture
async def test_action_with_media(
    db_session: AsyncSession,
    test_media: Media,
) -> Action:
    """Создает тестовую акцию с привязанным медиафайлом."""
    action = Action(
        description='Акция с изображением',
        cafes=[],
        photo_id=test_media.id,
    )

    db_session.add(action)
    await db_session.commit()
    await db_session.refresh(action)
    return action


@pytest_asyncio.fixture
async def test_cafe(db_session: AsyncSession, test_media: Media) -> Cafe:
    """Создает тестовое кафе."""
    cafe = Cafe(
        name='Тестовое кафе',
        address='Тестовый адрес',
        phone='+79999999999',
        description='Тестовое описание',
        photo_id=test_media.id,
        is_active=True,
    )

    db_session.add(cafe)
    await db_session.commit()
    await db_session.refresh(cafe)
    return cafe


@pytest_asyncio.fixture
async def multiple_test_cafes(
    db_session: AsyncSession, test_media: Media,
) -> list[Cafe]:
    """Создает несколько тестовых кафе."""
    cafes = [
        Cafe(
            name='Тестовое кафе 1',
            address='Адрес 1',
            phone='+79999999991',
            description='Описание 1',
            photo_id=test_media.id,
            is_active=True,
        ),
        Cafe(
            name='Тестовое кафе 2',
            address='Адрес 2',
            phone='+79999999992',
            description='Описание 2',
            photo_id=test_media.id,
            is_active=True,
        ),
    ]

    for cafe in cafes:
        db_session.add(cafe)

    await db_session.commit()

    for cafe in cafes:
        await db_session.refresh(cafe)

    return cafes


# Фикстуры для тестовых данных временных слотов
@pytest_asyncio.fixture
async def test_timeslot(
    db_session: AsyncSession,
    test_cafe: Cafe
) -> TimeSlot:
    """Создаёт тестовый временной слот"""
    timeslot = TimeSlot(
        start_time=time(12, 0),
        end_time=time(13, 0),
        description='test timeslot description',
        cafe_id=test_cafe.id
    )
    db_session.add(timeslot)
    await db_session.commit()
    await db_session.refresh(timeslot)
    return timeslot


@pytest_asyncio.fixture
async def test_timeslot_for_overloop_check(
    db_session: AsyncSession,
    test_cafe: Cafe
) -> TimeSlot:
    """Создаёт тестовый временной слот для проверки пересечений"""
    timeslot = TimeSlot(
        start_time=time(14, 0),
        end_time=time(15, 0),
        description='timeslot for overloop update check',
        cafe_id=test_cafe.id
    )
    db_session.add(timeslot)
    await db_session.commit()
    await db_session.refresh(timeslot)
    return timeslot
