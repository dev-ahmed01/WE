# templates

One directory per approved master template (MT-S, MT-C, MT-P — the three
"approved references" named in `AGENTS.md`: One Person Office, Managed
Office South Bangalore, WE 1001 Jayanagar). Each `templates/<id>/template.json`
mirrors that family's entry in `master.spec.json` — **`master.spec.json`
remains the single source of truth**; this directory is a convenience
view for template-focused tooling and for Dashboard-WE integration work,
not a second place to edit template metadata. `tools/validate_master_spec.py`
only validates `master.spec.json` itself; these manifests are regenerated
from it, not hand-maintained — if you change a family in `master.spec.json`,
regenerate the matching `templates/<id>/template.json` the same way (see
the inline script used to create them in
`docs/architecture/MIGRATION_MAP.md`'s Stage 3 entry) rather than editing
both by hand and risking drift.

## What's here and what isn't

- `MT-S/template.json`, `MT-C/template.json`, `MT-P/template.json` —
  registry manifests: canonical source, approved reference page, ordered
  section IDs, the content contract they point at
  (`contracts/content.schema.json#/$defs/pageInstance`).
- **No `content.json` page instances yet.** Populating these — the
  actual page-specific values (title, hero copy, section content) that
  would let a renderer reproduce a page from template + data — is real
  content-modeling work, not a mechanical extraction, and for MT-S in
  particular it is blocked on a content-divergence audit across 5 page
  instances that differ structurally, not just in text (see
  `docs/architecture/DUPLICATE_SECTIONS.md`). Not fabricated here.
- **No live rendering wired to these files.** `packages/site_builder/`
  (via `pipeline.py` and `pages/*.py`) remains the live, verified build
  path. See `packages/renderer/README.md` for the one piece of rendering
  logic (SEO head generation) that genuinely is shared/reusable today,
  and what's missing for full section-body rendering.

See `docs/architecture/MIGRATION_REPORT.md` for the per-page, per-family
status (regenerate with `python3 tools/generate_migration_report.py`
after any registry change), and `tools/template_impact.py` for
dependency/impact queries against the registry.
