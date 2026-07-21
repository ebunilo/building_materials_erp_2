"""Empty initial migration — all tables created by future feature branches."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Tables will be added by individual feature migrations.
    # This migration only establishes the baseline revision.
    pass


def downgrade() -> None:
    pass
