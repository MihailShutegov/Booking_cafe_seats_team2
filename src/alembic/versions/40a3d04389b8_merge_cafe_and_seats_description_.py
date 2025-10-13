"""merge cafe and seats/description migrations

Revision ID: 40a3d04389b8
Revises: 20628322c6e8, c9748c7e8672
Create Date: 2025-10-13 08:16:20.918800

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '40a3d04389b8'
down_revision: Union[str, Sequence[str], None] = ('20628322c6e8', 'c9748c7e8672')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
