"""Canonical project paths shared by every builder package.

The project is organised as a clean master/ tree of buckets:

    master/static/            design system + shared static components
                              (colors/design-system, buttons, cards, forms,
                              navigation, sections, footer, dialogs, plus the
                              shared runtime/ and global styles/)
    master/dynamic/           per-section design modules (content-driven)
    master/pages/static/      fixed pages (home, enquiry, legal, error, locations)
    master/pages/dynamic/<cat>/   per-category page content + its template
                              (city, country, solution, category, property)
    master/database/          data (pages, navigation, solutions, locations)

The build engine itself lives outside master/ in do-not-touch/engine/ so
the master/ tree the client edits stays design-only. Every builder resolves
content through the bucket constants below rather than hard-coding the
layout, so the folders can move without touching read sites scattered
across the pipeline.
"""
import os
from pathlib import Path

# paths.py lives at do-not-touch/engine/site_builder/paths.py -> ROOT is 3 up.
ROOT = Path(__file__).resolve().parents[3]

MASTER = ROOT / "master"
STATIC = MASTER / "static"
DYNAMIC = MASTER / "dynamic"
PAGES = MASTER / "pages" / "dynamic"
STATIC_PAGES = MASTER / "pages" / "static"
DB = MASTER / "database"
# The shared runtime/, styles/ and design-system/ now live under master/static/.
# OTHER is retained as a compatibility alias (it only ever prefixed those three)
# so existing ``OTHER / "runtime|styles|design-system/..."`` reads resolve there.
OTHER = STATIC

# The old source/ tree is gone; every caller now resolves content through
# the bucket constants above. SRC intentionally points at a non-existent
# path so any un-migrated ``SRC / "..."`` read fails loudly at build time
# instead of silently resolving somewhere wrong.
SRC = Path(os.environ.get("EMLEN_SRC", ROOT / "__source_moved_into_master__"))
