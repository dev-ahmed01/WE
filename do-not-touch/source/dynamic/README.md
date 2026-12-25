# do-not-touch/source/dynamic

Target home for extracted, independently identifiable website sections,
one directory per registered section ID from `master.spec.json` (e.g.
`do-not-touch/source/dynamic/solution/SSHR/{section.html,styles.css,behaviour.js,schema.json,defaults.json,tests/}`).

Static component centralisation (`do-not-touch/source/static/`) and the pipeline
module split landed first and are verified — see
`docs/architecture/MIGRATION_MAP.md` — satisfying the brief's own
ordering ("do not proceed to master template consolidation until the
reusable packages are stable").

## Why this directory is still empty, and what happens instead

`master.spec.json`'s 52 registered sections each carry a `content_schema`
pointer, but it is the *same* generic pointer for every section
(`contracts/content.schema.json#/$defs/section`) — there is no
per-section schema or default-content data anywhere in the codebase to
mechanically copy into a `schema.json`/`defaults.json` pair. Producing
those files for real would mean doing the actual content-modeling work:
reading each section's current markup, working out which values are
page-specific content versus which are structural, and writing a schema
that captures that distinction. That is exactly the "content separation"
work Stage 3 asks for (page identifier, master template ID, structured
content values, SEO metadata, compatible with a future Postgres-backed
CMS contract) — for the three approved masters (MT-S, MT-C, MT-P) in
particular.

Generating placeholder `schema.json`/`defaults.json` files now, ahead of
that modeling, would produce 27 directories (the unique section count
across MT-S/MT-C/MT-P) that look like progress but carry no real
information — worse than not creating them, since a future reader would
reasonably assume a populated `schema.json` reflects actual analysis.
Rather than fabricate that, this pass moves straight to Stage 3's
template/content-separation work for the three approved masters, where
each section's real content model gets extracted as part of building the
template, not as a disconnected pre-step. `do-not-touch/source/dynamic/` gets
populated as a byproduct of that work landing, not before it.

## Known duplicate section implementations (Stage 2 point 4)

See `docs/architecture/DUPLICATE_SECTIONS.md` for the full catalogue.
Summary: the One-Person-Office page family (`one-person`,
`private-office`, `small-team-office`, `large-team-office`,
`full-floor-office` — 5 page keys) is **genuinely duplicated at the
source level** — 5 separate ~2,600-line `master.html` files (confirmed
by diff: near byte-identical CSS/structure/embedded images, differing
only in page-specific title/meta/copy) — not a single shared
implementation. This is the single largest duplication in the codebase
and is exactly what MT-S (the Solution master template) in Stage 3 is
for: one canonical template, 5 rows of page content. By contrast, the
`GSEQ` (global shared enquiry form) section genuinely *is* already
consolidated — registered once in `master.spec.json` and consumed by
all three primary master families (MT-S, MT-C, MT-P) from the single
`do-not-touch/source/static/forms/enquiry.html` migrated earlier in this stage, not
duplicated per family.
