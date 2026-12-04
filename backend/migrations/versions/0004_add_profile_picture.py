"""Add student profile picture URL.

Revision ID: 0004_profile_picture
Revises: 0003_private_messages
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_profile_picture"
down_revision = "0003_private_messages"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("user", sa.Column("profile_picture_url", sa.String(length=1000), nullable=True))
    op.add_column("user", sa.Column("profile_picture_public_id", sa.String(length=255), nullable=True))

def downgrade():
    op.drop_column("user", "profile_picture_public_id")
    op.drop_column("user", "profile_picture_url")
