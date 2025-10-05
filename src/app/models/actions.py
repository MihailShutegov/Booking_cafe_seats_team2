from sqlalchemy import JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Action(Base):
    """Модель для хранения информации об акциях."""

    __tablename__ = 'actions'

    description: Mapped[str] = mapped_column(Text, nullable=False)
    cafes_id: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    photo_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )

    # Relationships (закомментированы, т. к. модели могут быть еще не созданы)
    # cafes = relationship("Cafe", back_populates="actions")
    # media = relationship("Media", back_populates="action")

    def __str__(self) -> str:
        return f'Action(id={self.id}, description={self.description[:50]}...)'
