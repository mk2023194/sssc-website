"""Add scholarship verification workflow fields.

Revision ID: 0005_listing_verification
Revises: 0004_profile_picture
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_listing_verification"
down_revision = "0004_profile_picture"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("listing", sa.Column("source_url", sa.String(length=1000), nullable=True))
    op.add_column("listing", sa.Column("eligibility_summary", sa.Text(), nullable=True))
    op.add_column("listing", sa.Column("funding_type", sa.String(length=40), nullable=True))
    op.add_column("listing", sa.Column("funding_details", sa.Text(), nullable=True))
    op.add_column("listing", sa.Column("application_status", sa.String(length=20), nullable=False, server_default="unknown"))
    op.add_column("listing", sa.Column("verification_status", sa.String(length=20), nullable=False, server_default="pending"))
    op.add_column("listing", sa.Column("official_source_checked", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("listing", sa.Column("eligibility_checked", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("listing", sa.Column("funding_checked", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("listing", sa.Column("deadline_checked", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("listing", sa.Column("application_link_checked", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("listing", sa.Column("verification_notes", sa.Text(), nullable=True))
    op.add_column("listing", sa.Column("verified_by", sa.Integer(), nullable=True))
    op.add_column("listing", sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True))
    op.create_foreign_key("fk_listing_verified_by_user", "listing", "user", ["verified_by"], ["id"])

def downgrade():
    op.drop_constraint("fk_listing_verified_by_user", "listing", type_="foreignkey")
    for column in ("verified_at", "verified_by", "verification_notes", "application_link_checked",
                   "deadline_checked", "funding_checked", "eligibility_checked",
                   "official_source_checked", "verification_status", "application_status",
                   "funding_details", "funding_type", "eligibility_summary", "source_url"):
        op.drop_column("listing", column)
