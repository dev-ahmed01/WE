"""Shared rendering engine -- the single entry point Stage 3 asks for:
"usable by both the WE build process and Dashboard-WE publishing...
do not maintain two independent implementations of the same template
renderer."

Honest scope: this currently covers the **SEO/head layer only**
(make_head, json_ld) -- title, meta description, canonical, robots,
Open Graph, JSON-LD. It does not cover section-body HTML rendering:
no generic "render section X with content Y" function exists anywhere
in this codebase yet (WE's page composition in
do-not-touch/source/site_builder/pages/*.py is still bespoke per-family string
patching against each page's own master.html, not generic section
rendering from structured content -- see
docs/architecture/MIGRATION_REPORT.md for exactly which families still
work that way). Building that out is real, substantial follow-on work,
not something this module can shortcut.

What IS real here: make_head/json_ld in do-not-touch/source/site_builder/seo.py
are already pure functions of (page dict, metas dict, ...) -> str, with
no dependency on WE's build-time file layout beyond reading a handful
of static assets by path. WE's own build already calls these exact
functions (see do-not-touch/source/site_builder/pipeline.py); nothing new was
built for WE -- this module just re-exports what's already proven, so
there is one canonical implementation to point a second consumer at.

For Dashboard-WE to actually use this: there is no private package
registry for either repo, so "import from WE" is not available to
Dashboard-WE out of the box. The two honest options are (a) Dashboard-WE
vendors a copy of this directory with a provenance comment and a CI
drift-check against WE's copy (the interim approach -- see
docs/architecture/MIGRATION_MAP.md's Stage 3 entry and
docs/architecture/RENDERER_INTEGRATION.md for the drift-check mechanism
this stage set up), or (b) WE's build is changed to publish this
package to a registry Dashboard-WE's dependency manager can reach
(a real infra decision -- which registry, who hosts it -- that wasn't
made unilaterally here).
"""
import sys
from pathlib import Path

# Match the exact import convention tools/build.py already uses: add
# do-not-touch/source/ (this file's parent directory) to sys.path, then import
# site_builder as a top-level package. There is no do-not-touch/source/__init__.py
# (by design -- see tools/build.py), so `from master.site_builder...`
# would not work; this mirrors the real, working mechanism instead of
# inventing a second one.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from site_builder.seo import make_head, json_ld  # noqa: E402,F401

__all__ = ["make_head", "json_ld"]
