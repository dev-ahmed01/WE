"""Prune never-used legacy CMS tables only on a verifiably empty fresh install.

Revision 0014; follows 0013. No populated table is ever dropped. If any legacy
record exists or module_pages references a legacy page, retain ALL legacy
tables for compatibility. An empty KVM has only Modules, Pages, Leads, auth,
audit and publication tables in the PostgreSQL public schema.
"""
from alembic import op
import sqlalchemy as sa

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None

LEGACY = [
    "publications", "template_revisions", "pages", "templates",
    "categories", "shared_content", "redirects", "media", "properties",
]


def upgrade():
    bind = op.get_bind()
    present = set(sa.inspect(bind).get_table_names())
    remaining = [name for name in LEGACY if name in present]
    if not remaining:
        return
    if "module_pages" not in present:
        return
    try:
        if bind.execute(sa.text(
            "SELECT 1 FROM module_pages WHERE legacy_page_id IS NOT NULL LIMIT 1"
        )).first():
            return
        for table in remaining:
            # Names are internal constants, never untrusted function/manifest data.
            if bind.execute(sa.text('SELECT 1 FROM "' + table + '" LIMIT 1')).first():
                return
    except Exception:
        # Never purge when emptiness cannot be established.
        return
    for table in remaining:
        op.drop_table(table)


def downgrade():
    # No data loss is possible by downgrade; the old unused tables are not
    # restored, and revision metadata may be lowered safely.
    pass
