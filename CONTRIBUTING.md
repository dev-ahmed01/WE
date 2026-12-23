# Workspace by Emlen — contributor guide

Read `master.spec.json` and `docs/architecture/ARCHITECTURE.md` before editing. `main` is production sensitive; use a dedicated branch per change. WE owns the renderer, masters, section markup, CSS, JS and versioned contracts. Dashboard-WE owns page instances, editorial fields, SEO, media, users, leads and publication state. Treat existing Dashboard `official_pages` snapshots as legacy compatibility data, not masters.

The approved references are One Person Office, Managed Office South Bangalore and WE 1001 Jayanagar. Do not alter their design without explicit approval. Keep production URLs and noindex. Never edit generated `public/`; change the relevant bucket under `master/` (`master/pages/<category>/`, `master/static-pages/`, `master/static/`, `master/database/` or the engine in `master/other/site_builder/`), then build. Preserve DOM IDs and existing behaviours when adding `data-we-section`. Run `python3 tools/validate_master_spec.py`, the build, link/noindex checks, browser flow and visual comparisons before merging any runtime change. No production deploy from an incomplete branch. Preserve PostgreSQL records and immutable publications with additive migrations.

The ownership split above describes the current and target state; it isn't enforced at runtime yet. See `docs/architecture/MIGRATION_MAP.md` for open conflicts and gates.
