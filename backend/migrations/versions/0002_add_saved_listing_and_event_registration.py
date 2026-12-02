"""Add student saved listings and event registrations.

Revision ID: 0002_student_features
Revises: 0001_baseline
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_student_features"
down_revision = "0001_baseline"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "saved_listing",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("listing_id", sa.Integer(), sa.ForeignKey("listing.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "listing_id", name="uq_saved_listing_user_listing"),
    )
    op.create_table(
        "event_registration",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("event_id", sa.Integer(), sa.ForeignKey("event.id"), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="registered"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "event_id", name="uq_event_registration_user_event"),
    )

def downgrade():
    op.drop_table("event_registration")
    op.drop_table("saved_listing")
