import uuid

from sqlalchemy import LargeBinary
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Media(Base):
    """Модель для хранения медиафайлов в бинарном формате."""

    __tablename__ = 'media'

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    image: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
