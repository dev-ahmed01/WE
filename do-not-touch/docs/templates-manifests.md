# do-not-touch/source/property, do-not-touch/source/solution, do-not-touch/source/category

One directory per approved master template family — `do-not-touch/source/solution`
(MT-S), `do-not-touch/source/category` (MT-C), `do-not-touch/source/property` (MT-P): the three
"approved references" named in `CONTRIBUTING.md` (One Person Office, Managed
Office South Bangalore, WE 1001 Jayanagar). Each `do-not-touch/source/<family>/template.json`
mirrors that family's entry in `master.spec.json` — **`master.spec.json`
remains the single source of truth**; this directory is a convenience
view for template-focused tooling and for Dashboard-WE integration work,
not a second place to edit template metadata. `tools/validate_master_spec.py`
only validates `master.spec.json` itself; these manifests are regenerated
from it, not hand-maintained — if you change a family in `master.spec.json`,
regenerate the matching `do-not-touch/source/<family>/template.json` the same way (see
the inline script used to create them in
`docs/architecture/MIGRATION_MAP.md`'s Stage 3 entry) rather than editing
both by hand and risking drift.

## What's here and what isn't

- `solution/template.json`, `category/template.json`, `property/template.json` —
  registry manifests: canonical source, approved reference page, ordered
  section IDs, the content contract they point at
  (`contracts/content.schema.json#/$defs/pageInstance`).
- `solution/overrides/*.json` — the 4 non-canonical MT-S page instances
  (private-office, small-team-office, large-team-office,
  full-floor-office), each as a `difflib` patch against the canonical
  `one-person/master.html` rather than a full duplicated file. See
  `do-not-touch/source/site_builder/mt_s_pages.py` and
  `docs/architecture/DUPLICATE_SECTIONS.md` for what this is and how it
  was verified. This is **not** the `content.json` model below — it's a
  narrower, mechanically-safe fix for the physical file duplication,
  done first because it could be verified byte-identical; the patches
  are still HTML fragments, not structured content.
- `property/content/locations.json` — the registered location roster
  (Phase 1 of `docs/architecture/UNIFIED_TEMPLATE_SYSTEM_PLAN.md`):
  adding a new location is a content-file addition here, not a
  `pipeline.py` edit.
- **No `content.json` page instances yet.** Populating these — the
  actual page-specific values (title, hero copy, section content) that
  would let a generic renderer reproduce a page from template + data —
  is real content-modeling work, not a mechanical extraction, and for
  MT-S in particular the *markup* still differs structurally between
  instances (the "options" section layout, not just text) in a way that
  would need visual-regression tooling (which needs a real browser environment to run) to
  unify safely. Not fabricated here.
- **No live rendering wired to these files.** `do-not-touch/source/site_builder/`
  (via `pipeline.py` and `pages/*.py`) remains the live, verified build
  path, and continues to compose every page by calling the shared
  functions in `do-not-touch/source/site_builder/components/*.py` and reading the
  shared assets in `do-not-touch/source/static/` (and, once populated,
  `do-not-touch/source/dynamic/`) — never by duplicating that markup per page or per
  template family. A change to a shared component or a `do-not-touch/source/static/`
  asset therefore applies automatically to every page and template that
  calls it. See `do-not-touch/source/renderer/README.md` for the one piece of
  rendering logic (SEO head generation) that genuinely is
  shared/reusable today (its module docstring explains what's missing
  for full section-body rendering).

See `docs/architecture/MIGRATION_REPORT.md` for the per-page, per-family
status (regenerate with `python3 tools/generate_migration_report.py`
after any registry change), and `tools/template_impact.py` for
dependency/impact queries against the registry.
