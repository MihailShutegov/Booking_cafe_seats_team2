from typing import TYPE_CHECKING, List, Optional
from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Constants
from app.core.db import Base

if TYPE_CHECKING:
    from app.models import Cafe, Media


class Action(Base):
    __tablename__ = 'actions'

    description: Mapped[str] = mapped_column(
        String(Constants.DESCRIPTION_LEN),
        nullable=False,
    )
    photo_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey('media.id', ondelete='RESTRICT'),
        unique=True,
        nullable=True,
    )
    photo: Mapped[Optional['Media']] = relationship(
        'Media',
        back_populates='action',
    )
    cafes: Mapped[List['Cafe']] = relationship(
        'Cafe',
        secondary='cafe_actions',
        back_populates='actions',
        cascade='save-update, merge',
    )

    def __str__(self):
        return f'Action №{self.id}.'
