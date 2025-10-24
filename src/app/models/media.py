from uuid import UUID, uuid4

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import Constants
from app.core.db import Base


class Media(Base):
    __tablename__ = 'media'

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    image_path: Mapped[str] = mapped_column(
        String(Constants.FILE_PATH_LEN),
        nullable=False,
    )

    def __str__(self) -> str:
        return f'An image with id: {self.id}.'
