"""Initial database schema

Revision ID: 0beee55e061e
Revises: 
Create Date: 2026-12-16 18:11:23.715965

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0beee55e061e'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    from app.db.database import Base
    import app.models
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    """Downgrade schema."""
    from app.db.database import Base
    import app.models
    Base.metadata.drop_all(bind=op.get_bind())
