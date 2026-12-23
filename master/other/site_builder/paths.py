"""Canonical project paths shared by every builder package.

The project is organised as a single master/ tree of buckets:

    master/static/        shared static design components (css/js)
    master/dynamic/       shared dynamic design components
    master/pages/<cat>/   per-category page content + its template
    master/static-pages/  fixed pages (home, enquiry, legal, error, locations)
    master/database/      data (pages, navigation, solutions, locations)
    master/other/         the build engine and everything else

Every builder resolves content through the bucket constants below rather
than hard-coding the layout, so the folders can move without touching
read sites scattered across the pipeline.
"""
import os
from pathlib import Path

# paths.py lives at master/other/site_builder/paths.py -> ROOT is 3 up.
ROOT = Path(__file__).resolve().parents[3]

MASTER = ROOT / "master"
STATIC = MASTER / "static"
DYNAMIC = MASTER / "dynamic"
PAGES = MASTER / "pages"
STATIC_PAGES = MASTER / "static-pages"
DB = MASTER / "database"
OTHER = MASTER / "other"

# The old source/ tree is gone; every caller now resolves content through
# the bucket constants above. SRC intentionally points at a non-existent
# path so any un-migrated ``SRC / "..."`` read fails loudly at build time
# instead of silently resolving somewhere wrong.
SRC = Path(os.environ.get("EMLEN_SRC", ROOT / "__source_moved_into_master__"))
