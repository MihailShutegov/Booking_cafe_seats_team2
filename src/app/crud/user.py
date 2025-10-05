from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Messages

# Импорт get_user_manager убран для избежания циклического импорта
from app.crud.base import CRUDBase
from app.logging import get_logger
from app.logging.decorators import log_database_operation
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser(CRUDBase):
    """CRUD операции для пользователей."""

    def __init__(self):
        super().__init__(User)
        self.logger = get_logger('user_crud')

    async def get(
        self,
        user_id: int,
        session: AsyncSession,
        current_user: Optional[User] = None,
    ) -> Optional[User]:
        """Получить активного пользователя по ID."""
        user_info = {
            'username': current_user.username if current_user else 'SYSTEM',
            'id': current_user.id if current_user else 'SYSTEM',
        }

        log_database_operation(
            'чтение',
            'users',
            user_id,
            user_info,
        )

        self.logger.debug(f'Поиск активного пользователя по ID: {user_id}')
        result = await session.execute(
            select(self.model).where(
                self.model.id == user_id,
                self.model.is_active.is_(True),
            ),
        )
        user = result.scalar_one_or_none()
        if user:
            self.logger.debug(
                f'Найден активный пользователь: {user.username} '
                f'(ID: {user.id})',
            )
        else:
            self.logger.warning(
                f'Активный пользователь не найден для ID: {user_id}',
            )
        return user

    async def get_including_inactive(
        self,
        user_id: int,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получить пользователя по ID включая неактивных."""
        return await super().get(user_id, session)

    async def get_by_email(
        self,
        email: str,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получить пользователя по email."""
        return await self.get_by_attribute('email', email, session)

    async def get_by_username(
        self,
        username: str,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получить пользователя по username."""
        return await self.get_by_attribute('username', username, session)

    async def get_by_email_or_phone(
        self,
        login: str,
        session: AsyncSession,
    ) -> Optional[User]:
        """Получить пользователя по email или phone."""
        # Сначала пробуем найти по email
        user = await self.get_by_email(login, session)
        if user:
            return user

        # Если не найден по email, ищем по phone
        return await self.get_by_attribute('phone', login, session)

    async def get_multi(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
    ) -> list[User]:
        """Получить список всех активных пользователей."""
        result = await session.execute(
            select(self.model)
            .where(self.model.is_active.is_(True))
            .offset(skip)
            .limit(limit),
        )
        return result.scalars().all()

    async def get_all_including_inactive(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
    ) -> list[User]:
        """Получить всех пользователей включая неактивных (для админов)."""
        return await super().get_multi(session, skip, limit)

    async def create_user(
        self,
        user_create: UserCreate,
        session: AsyncSession,
        user_manager=None,
        current_user: Optional[User] = None,
    ) -> User:
        """Создать пользователя через user_manager."""
        user_info = {
            'username': current_user.username if current_user else 'SYSTEM',
            'id': current_user.id if current_user else 'SYSTEM',
        }

        # user_manager должен быть передан извне
        if user_manager is None:
            raise ValueError(
                'user_manager обязателен для создания пользователя',
            )

        # Логируем создание пользователя
        log_database_operation(
            'создание',
            'users',
            None,
            user_info,
        )

        self.logger.info(
            f'Создание пользователя {user_create.username} '
            f'(email: {user_create.email}) пользователем '
            f'{user_info["username"]} (ID: {user_info["id"]})',
        )

        # Создаем пользователя напрямую через SQLAlchemy
        # Хешируем пароль
        hashed_password = user_manager.password_helper.hash(
            user_create.password,
        )

        # Определяем email для пользователя
        user_email = user_create.email
        # Если email не указан, оставляем его пустым (None)

        # Создаем объект пользователя
        user = User(
            username=user_create.username,
            email=user_email,
            phone=user_create.phone,
            tg_id=user_create.tg_id,
            role=UserRole(user_create.role),
            hashed_password=hashed_password,
            is_active=True,
            is_superuser=False,
            is_verified=False,
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)

        # Логируем успешное создание
        log_database_operation(
            'создание',
            'users',
            user.id,
            user_info,
        )

        self.logger.info(
            f'Пользователь {user_create.username} успешно создан '
            f'с ID {user.id} пользователем {user_info["username"]} '
            f'(ID: {user_info["id"]})',
        )

        return user

    async def update_user(
        self,
        user_id: int,
        user_update: UserUpdate,
        session: AsyncSession,
        user_manager=None,
        current_user: Optional[User] = None,
    ) -> Optional[User]:
        """Обновить пользователя через user_manager."""
        user_info = {
            'username': current_user.username if current_user else 'SYSTEM',
            'id': current_user.id if current_user else 'SYSTEM',
        }

        user = await self.get(user_id, session, current_user)
        if not user:
            return None

        if user_manager is None:
            raise ValueError(
                'user_manager обязателен для обновления пользователя',
            )

        # Логируем обновление пользователя
        log_database_operation(
            'обновление',
            'users',
            user_id,
            user_info,
        )

        self.logger.info(
            f'Обновление пользователя {user.username} (ID: {user_id}) '
            f'пользователем {user_info["username"]} (ID: {user_info["id"]})',
        )

        # Обновляем пользователя напрямую через SQLAlchemy
        # чтобы избежать проверок уникальности email в FastAPI Users
        update_data = user_update.model_dump(exclude_unset=True)

        # Проверяем email
        if 'email' in update_data:
            new_email = update_data['email']
            if new_email == user.email:
                # Если email не изменился, исключаем его из обновления
                del update_data['email']
            else:
                # Если email изменился, проверяем уникальность
                existing_user = await self.get_by_email(new_email, session)
                if existing_user and existing_user.id != user.id:
                    # Email уже занят другим пользователем
                    raise ValueError(
                        Messages.EMAIL_ALREADY_EXISTS_MSG,
                    )
                # Email свободен - оставляем для обновления

        # Обновляем поля напрямую
        for field, value in update_data.items():
            if hasattr(user, field):
                setattr(user, field, value)

        # Если есть пароль, хешируем его
        if 'password' in update_data:
            if user_manager is None:
                raise ValueError(
                    'user_manager обязателен для обновления пароля',
                )
            user.hashed_password = user_manager.password_helper.hash(
                update_data['password'],
            )

        # Сохраняем изменения
        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user

    async def deactivate(
        self,
        user_id: int,
        session: AsyncSession,
        current_user: Optional[User] = None,
    ) -> Optional[User]:
        """Деактивировать пользователя (мягкое удаление)."""
        user_info = {
            'username': current_user.username if current_user else 'SYSTEM',
            'id': current_user.id if current_user else 'SYSTEM',
        }

        # Получаем пользователя без фильтра is_active
        user = await self.get_including_inactive(user_id, session)
        if not user:
            return None

        # Логируем деактивацию пользователя
        log_database_operation(
            'деактивация',
            'users',
            user_id,
            user_info,
        )

        self.logger.info(
            f'Деактивация пользователя {user.username} (ID: {user_id}) '
            f'пользователем {user_info["username"]} (ID: {user_info["id"]})',
        )

        user.is_active = False
        session.add(user)
        await session.commit()

        # Логируем успешную деактивацию
        self.logger.info(
            f'Пользователь {user.username} (ID: {user_id}) '
            f'успешно деактивирован пользователем {user_info["username"]} '
            f'(ID: {user_info["id"]})',
        )

        return user

    async def get_by_role(
        self,
        role: UserRole,
        session: AsyncSession,
    ) -> list[User]:
        """Получить пользователей по роли."""
        result = await session.execute(
            select(self.model).where(
                self.model.role == role,
                self.model.is_active.is_(True),
            ),
        )
        return result.scalars().all()

    async def soft_delete(
        self,
        user_id: int,
        session: AsyncSession,
    ) -> Optional[User]:
        """Алиас для deactivate."""
        return await self.deactivate(user_id, session)


# Создаем экземпляр CRUD класса для пользователей
user_crud = CRUDUser()
