# Migration map and conflict register

| Current location | Proposed authority | Safe migration | Gate |
| --- | --- | --- | --- |
| WE bespoke `source/pages/one-person/master.html` and copied derivative masters | MT-S renderer in WE | Extract editable values by section, preserve original route and visuals; do not duplicate source again | Desktop/tablet/mobile pixel and interaction checks |
| WE Managed Office `master.html` | MT-C in WE | Extract stable sections and content schema incrementally | Route, SEO, form, nav and footer parity |
| WE Jayanagar `workspaces/master.html` | MT-P in WE | Keep source until gallery/amenity/lead interactions have coverage | Image, offer, view-more and form parity |
| WE Python composers and `pipeline.py` string patches | WE renderer modules | Replace one route family at a time, assert output equivalence | Built HTML diff excluding versioned metadata |
| Dashboard `official_pages/` and `official_templates.py` | Immutable WE release | Read legacy snapshots while new pages pin WE template digest; never overwrite old versions | Preview/publish parity and historical page replay |
| Dashboard `Page.template_snapshot`, `Publication.html` | Dashboard data/history | Keep old columns/records; add nullable renderer fields and content JSON | Re-render dual-read, rollback to stored HTML |
| WE `navigation.json`, `solutions.json`, Dashboard catalogue and dynamic groups | Contract-backed route catalogue | Introduce versioned feed, validate targets and aliases, preserve existing href | Link crawl + nav/footer parity |
| WE live patches + Dashboard dynamic route activation | Versioned publish bridge | Keep static patches and immutable dynamic snapshots during transition | Revision atomics, cache/rollback and noindex |
| Lead forms and WhatsApp fallback | Dashboard-managed lead ingestion with WE form UI | Inventory actual endpoints and consent/retention before migration | No lost submissions or changed fallback |

**Conflict:** Admin currently owns copied HTML masters, violating desired ownership. Maintain compatibility until a pinned WE renderer can interpret old publications. Do not delete those copies or rewrite existing rows. **Conflict:** Section IDs are declared but not yet emitted on all routes; annotate in a tested runtime stage. **Conflict:** No dedicated generated `/search/`; leave current filter URL unchanged. **Unknown:** Production-created dynamic URLs and historical rows require a read-only export before claiming complete production URL coverage.

Rollback Stage 1: revert only the new registry, contracts, validator, docs and AGENTS commit; generated site and database remain untouched. Later stages must preserve old renderer and publication snapshots for rollback.

## Stage 2 migration log (packages/)

One component/section migrated at a time; each row's build output was
diffed byte-for-byte against the pre-migration baseline (PDF outputs
compared after stripping embedded `CreationDate`/`ModDate`, per the known
non-determinism already documented in `docs/project-structure.md`).

| Component | From | To | Consumers updated | Verified |
| --- | --- | --- | --- | --- |
| Buttons | `source/components/buttons/buttons.css` | `packages/static/buttons/buttons.css` | `packages/site_builder/pipeline.py` (2 call sites: main page CSS bundle, legal-page CSS bundle) | Build output byte-identical (PDFs identical after date-strip); `tools/check_links.py`, `tools/check_noindex.py`, `tools/check_navigation.js`, `tools/validate_master_spec.py` all pass unchanged |
| Forms | `source/components/forms/{forms.css,enquiry.html}` | `packages/static/forms/{forms.css,enquiry.html}` | `packages/site_builder/pipeline.py` (5 call sites: main page bundle, enquiry page, locations page, city page, solution-family pages; `DEDICATED_ENQUIRY_FORM` constant). `master.spec.json`'s `GSEQ` (global Enquiry) section `source` field updated to match — this is the first component migration that also required a registry update, since GSEQ is a registered section | Build output byte-identical (PDFs identical after date-strip); full check suite + `tools/validate_master_spec.py` pass |
| Cards, Dialogs, Sections | `source/components/{cards,enquiry-dialog,sections}/*` | `packages/static/{cards,dialogs,sections}/*` | `packages/site_builder/pipeline.py` (8 call sites) and `packages/site_builder/components/cards.py` (`quadrant_highlights()`) | Caught and fixed a real bug before commit: `cards.py` used `ROOT` without importing it, which crashed the build entirely (`NameError`) — this is exactly why the rebuild-and-diff step runs on every migration, not just a spot check. After the fix: build output byte-identical, full check suite + spec validator pass |
| Navigation, Footer | `source/components/{navigation,footer}/*` | `packages/static/{navigation,footer}/*` | `packages/site_builder/pipeline.py`, `packages/site_builder/components/footer.py`; `master.spec.json` updated in 22 places (all 11 templates' `component_dependencies`, plus `GSEQ`-adjacent section/route `source`/`behaviour_dependencies` entries referencing `navigation.js`/`footer/template.html`); `tools/check_navigation.js` (a standalone audit script with its own hardcoded source path, not part of the build) updated; `docs/project-structure.md` editing guide updated | Caught a second real issue: `tools/check_navigation.js` read `source/components/navigation/navigation.js` directly and would have silently kept passing against a stale copy if `git mv` hadn't deleted the old path (it failed loudly with ENOENT instead, since the file no longer existed at all) — fixed. Build output byte-identical, full check suite + spec validator pass. Playwright browser suite (`npm run test:browser`) could not run in this sandbox (Chromium download blocked by network allowlist) — left for WE's own CI, which runs it on every push; not claimed as passed locally |
| Design tokens | `source/pages/solution/design-tokens.css` | `packages/design-system/tokens.css` | `packages/site_builder/pipeline.py` (2 call sites, solution-family pages) | Build output byte-identical, full check suite + spec validator pass. See `packages/design-system/README.md` for why broader token *adoption* (rewiring other components to consume these vars) is intentionally deferred, not done as part of this move |

All static components that exist as distinct shared implementations in
this codebase are now migrated (see `packages/static/README.md` for the
full list, and for why Inputs/Icons/Badges/Tabs/Accordions/loading-error
states were *not* fabricated as empty packages — they don't exist as
separate implementations today). Three lessons carried forward from this
pass, each caught by the rebuild-and-diff discipline before a bad commit
landed, not after:

1. **Grep `master.spec.json` for the path too, not just the Python
   source** — a migrated file can be both a build-time include *and* a
   registered section's `source` (caught on the Forms/`GSEQ` migration).
2. **A missing `ROOT` import fails loudly, which is good, but only if
   something actually runs the build** — `cards.py` crashed the whole
   build with a `NameError` until fixed; a change that only touches
   string literals without ever executing the code path would not have
   caught it (caught on the Cards migration).
3. **Grep `tools/` too, not just `packages/`** — `check_navigation.js` is
   a standalone audit script with its own hardcoded path to the same
   source file; it is not part of the build and would not have been
   caught by a build-output diff alone (caught on the Navigation
   migration).

## Build pipeline refactor (`packages/site_builder/pipeline.py` modularization)

`pipeline.py` (1,794 lines) split into focused modules by responsibility —
see `packages/site-builder/README.md` for the full table and why the
split lives in the existing underscore-named `packages/site_builder/`
package rather than literally at `packages/site-builder/` (Python import
paths can't contain a hyphen). In one pass, since every extracted
function and constant moved with no logic change (pure relocation, same
pattern as the component migrations above): `config.py` (site-wide
constants), `assets.py` (asset processing), `html_parsing.py` (head/body
splitting, CSS/JS generation), `navigation.py` (navigation generation),
`media.py` (icon/OG generation), `seo.py` (SEO generation — `<head>` and
JSON-LD). `pipeline.py` itself is now specifically the static-page-
generation orchestrator (`main()` and the per-page build loop) and
shrank to 1,475 lines. Template composition (`pages/*.py`) and section
rendering for shared components (`components/*.py`) were already split
out before this stage — this pass only needed to address the parts that
were still inline in `pipeline.py`.

Verification: confirmed via `grep` that no file outside `pipeline.py`
imports from it (only `tools/build.py`, which imports `main` and is
unchanged), so this was a zero-consumer-impact move. `python3 -c
"import ast; ast.parse(...)"` confirmed every new file and the edited
`pipeline.py` parse cleanly before attempting a build. Full rebuild:
output byte-identical to the pre-refactor build (same known PDF-timestamp
exception), full check suite + spec validator pass.

## Dynamic section extraction: scoped, not fabricated

`packages/dynamic/` stays unpopulated this stage — see
`packages/dynamic/README.md` for why generating empty-content
`schema.json`/`defaults.json` scaffolds now (ahead of the actual content
modeling) would be hollow busywork rather than real progress, and why
that modeling is Stage 3's job for the three approved masters. Stage 2
point 4 (identify duplicate section implementations) is done instead and
written up with verified diffs in
`docs/architecture/DUPLICATE_SECTIONS.md`: the One-Person-Office page
family is 5 separately-maintained ~2,600-line `master.html` files
(confirmed by diff, not assumed), which is exactly what Stage 3's MT-S
master template replaces.
