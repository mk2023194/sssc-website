"""Baseline the pre-existing SSSC production schema.

Revision ID: 0001_baseline
Revises: None
"""
revision = "0001_baseline"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Intentionally empty: the six original tables already exist in Neon.
    pass

def downgrade():
    # Never drop the pre-existing production schema as part of baseline rollback.
    pass
