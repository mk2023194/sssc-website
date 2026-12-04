"""Add private student direct messages.

Revision ID: 0003_private_messages
Revises: 0002_student_features
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_private_messages"
down_revision = "0002_student_features"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "direct_message",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sender_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("recipient_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_direct_message_sender_id", "direct_message", ["sender_id"])
    op.create_index("ix_direct_message_recipient_id", "direct_message", ["recipient_id"])
    op.create_index("ix_direct_message_created_at", "direct_message", ["created_at"])


def downgrade():
    op.drop_index("ix_direct_message_created_at", table_name="direct_message")
    op.drop_index("ix_direct_message_recipient_id", table_name="direct_message")
    op.drop_index("ix_direct_message_sender_id", table_name="direct_message")
    op.drop_table("direct_message")
