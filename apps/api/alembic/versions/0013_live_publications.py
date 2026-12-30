"""Add public URL and active publication pointer (safe forward migration).

Revision ID: 0013
Revises: 0012
No existing content or publication is dropped; publication activation is
explicit, not inferred from the page's editable status.
"""
from alembic import op
import sqlalchemy as sa

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    names = {c["name"] for c in inspector.get_columns("module_pages")}
    # Contabo's older Dashboard-WE deployed a different 0012 revision which
    # purged legacy tables rather than adding these compatibility columns.
    # An imported database stamped at 0012 must still converge safely.
    for key, kind in (
        ("legacy_page_id", sa.Integer()),
        ("seo", sa.JSON()),
        ("template_snapshot", sa.JSON()),
    ):
        if key not in names:
            op.add_column("module_pages", sa.Column(key, kind, nullable=True))
    if "public_path" not in names:
        op.add_column("module_pages", sa.Column("public_path", sa.String(400), nullable=True))
    if "active_publication_id" not in names:
        op.add_column("module_pages", sa.Column("active_publication_id", sa.Integer(), nullable=True))
    indexes = {i["name"] for i in sa.inspect(op.get_bind()).get_indexes("module_pages")}
    if "uq_module_pages_active_public_path" not in indexes:
        op.create_index(
            "uq_module_pages_active_public_path", "module_pages", ["public_path"],
            unique=True, postgresql_where=sa.text("public_path IS NOT NULL AND deleted_at IS NULL"),
            sqlite_where=sa.text("public_path IS NOT NULL AND deleted_at IS NULL"),
        )


def downgrade():
    # Retain URL mapping and publication history if a release rolls back.
    pass
