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

Rollback Stage 1: revert only the new registry, contracts, validator, docs and CONTRIBUTING.md commit; generated site and database remain untouched. Later stages must preserve old renderer and publication snapshots for rollback.

## Stage 2 migration log (packages/)

One component/section migrated at a time; each row's build output was
diffed byte-for-byte against the pre-migration baseline (PDF outputs
compared after stripping embedded `CreationDate`/`ModDate`, per the known
non-determinism already documented in `docs/project-structure.md`).

| Component | From | To | Consumers updated | Verified |
| --- | --- | --- | --- | --- |
| Buttons | `source/components/buttons/buttons.css` | `do-not-touch/source/static/buttons/buttons.css` | `do-not-touch/source/site_builder/pipeline.py` (2 call sites: main page CSS bundle, legal-page CSS bundle) | Build output byte-identical (PDFs identical after date-strip); `tools/check_links.py`, `tools/check_noindex.py`, `tools/check_navigation.js`, `tools/validate_master_spec.py` all pass unchanged |
| Forms | `source/components/forms/{forms.css,enquiry.html}` | `do-not-touch/source/static/forms/{forms.css,enquiry.html}` | `do-not-touch/source/site_builder/pipeline.py` (5 call sites: main page bundle, enquiry page, locations page, city page, solution-family pages; `DEDICATED_ENQUIRY_FORM` constant). `master.spec.json`'s `GSEQ` (global Enquiry) section `source` field updated to match — this is the first component migration that also required a registry update, since GSEQ is a registered section | Build output byte-identical (PDFs identical after date-strip); full check suite + `tools/validate_master_spec.py` pass |
| Cards, Dialogs, Sections | `source/components/{cards,enquiry-dialog,sections}/*` | `do-not-touch/source/static/{cards,dialogs,sections}/*` | `do-not-touch/source/site_builder/pipeline.py` (8 call sites) and `do-not-touch/source/site_builder/components/cards.py` (`quadrant_highlights()`) | Caught and fixed a real bug before commit: `cards.py` used `ROOT` without importing it, which crashed the build entirely (`NameError`) — this is exactly why the rebuild-and-diff step runs on every migration, not just a spot check. After the fix: build output byte-identical, full check suite + spec validator pass |
| Navigation, Footer | `source/components/{navigation,footer}/*` | `do-not-touch/source/static/{navigation,footer}/*` | `do-not-touch/source/site_builder/pipeline.py`, `do-not-touch/source/site_builder/components/footer.py`; `master.spec.json` updated in 22 places (all 11 templates' `component_dependencies`, plus `GSEQ`-adjacent section/route `source`/`behaviour_dependencies` entries referencing `navigation.js`/`footer/template.html`); `tools/check_navigation.js` (a standalone audit script with its own hardcoded source path, not part of the build) updated; `docs/project-structure.md` editing guide updated | Caught a second real issue: `tools/check_navigation.js` read `source/components/navigation/navigation.js` directly and would have silently kept passing against a stale copy if `git mv` hadn't deleted the old path (it failed loudly with ENOENT instead, since the file no longer existed at all) — fixed. Build output byte-identical, full check suite + spec validator pass. Playwright browser suite (`npm run test:browser`) runs in WE's own CI on every push rather than locally, and is not claimed as passed outside of CI |
| Design tokens | `source/pages/solution/design-tokens.css` | `do-not-touch/source/design-system/tokens.css` | `do-not-touch/source/site_builder/pipeline.py` (2 call sites, solution-family pages) | Build output byte-identical, full check suite + spec validator pass. See `do-not-touch/source/design-system/README.md` for why broader token *adoption* (rewiring other components to consume these vars) is intentionally deferred, not done as part of this move |

All static components that exist as distinct shared implementations in
this codebase are now migrated (see `do-not-touch/source/static/README.md` for the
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
3. **Grep `tools/` too, not just `do-not-touch/source/`** — `check_navigation.js` is
   a standalone audit script with its own hardcoded path to the same
   source file; it is not part of the build and would not have been
   caught by a build-output diff alone (caught on the Navigation
   migration).

## Build pipeline refactor (`do-not-touch/source/site_builder/pipeline.py` modularization)

`pipeline.py` (1,794 lines) split into focused modules by responsibility —
see `do-not-touch/source/site-builder/README.md` for the full table and why the
split lives in the existing underscore-named `do-not-touch/source/site_builder/`
package rather than literally at `do-not-touch/source/site-builder/` (Python import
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

`do-not-touch/source/dynamic/` stays unpopulated this stage — see
`do-not-touch/source/dynamic/README.md` for why generating empty-content
`schema.json`/`defaults.json` scaffolds now (ahead of the actual content
modeling) would be hollow busywork rather than real progress, and why
that modeling is Stage 3's job for the three approved masters. Stage 2
point 4 (identify duplicate section implementations) is done instead and
written up with verified diffs in
`docs/architecture/DUPLICATE_SECTIONS.md`: the One-Person-Office page
family is 5 separately-maintained ~2,600-line `master.html` files
(confirmed by diff, not assumed), which is exactly what Stage 3's MT-S
master template replaces.

## Stage 3: templates/, content contract, dependency tooling, shared renderer (scoped)

**Done, real, verified:**
- `templates/{MT-S,MT-C,MT-P}/template.json` — manifests mirroring
  `master.spec.json`'s registry for the three approved masters (One
  Person Office, Managed Office South Bangalore, WE 1001 Jayanagar).
  `master.spec.json` stays the single source of truth; see
  `do-not-touch/source/templates-manifests.md`.
- `contracts/content.schema.json` (Stage 1) is the content-separation
  contract Stage 3 asks for (page identifier, template ID/version,
  route, SEO, per-section content) — reused, not reinvented.
- `tools/template_impact.py` — real dependency/impact-report tool
  (`--section`, `--family`, or full report), reads `master.spec.json`
  directly so it can't drift from the registry. Confirmed GSEQ/GSFQ are
  the only sections shared across more than one family (7 families
  each).
- `tools/generate_migration_report.py` → `docs/architecture/MIGRATION_REPORT.md`
  — every page, its master template, section dependencies, and *honest*
  status (no family is marked "migrated" unless a renderer and content
  separation actually exist and were verified).
- `do-not-touch/source/renderer/` — real, importable shared rendering engine,
  scoped honestly to the SEO/head layer (`make_head`, `json_ld`, already
  proven by WE's own build). See `docs/architecture/RENDERER_INTEGRATION.md`
  for why section-body rendering isn't in scope yet and what Dashboard-WE
  would need (vendor+drift-check, or a real package registry — an infra
  decision, not made unilaterally here).

**Explicitly not done, with reasons (see `do-not-touch/source/dynamic/README.md`,
`docs/architecture/DUPLICATE_SECTIONS.md`, `docs/architecture/MIGRATION_REPORT.md`):**
- No page content was migrated onto a master template. MT-C and MT-P
  each have one page instance; MT-S has 5 genuinely-diverging page
  instances (not just text differences — the Options section's
  structure differs between pages). Unifying any of these safely needs
  either a full structural content-divergence audit (MT-S) or careful
  extraction tooling that doesn't exist yet (MT-C/MT-P), and verifying
  the result needs visual regression, which runs in CI rather than locally. Rather
  than hand-extract large HTML files with embedded base64 images under
  time pressure and risk a wrong or silently-fabricated result, this is
  left as the clearly-scoped next piece of work.
- No cross-repo wiring into Dashboard-WE. Editing a second repository's
  dependencies/CI without being able to verify the combined result is
  exactly the kind of risk this engagement's rules (dedicated branch,
  test before completing, no incomplete deploys) exist to prevent.

Verified: full rebuild byte-identical to the pre-Stage-3 build (same
known PDF-timestamp exception), `validate_master_spec.py` passes,
`template_impact.py` and `generate_migration_report.py` both run
cleanly end to end.

## Stage 3 follow-up: MT-S duplicate source files removed

Continuing from "No page content was migrated onto a master template"
above: the MT-S family's physical file duplication (5 separately
maintained ~2,600-line `master.html` copies) has now been resolved,
without attempting the larger structural unification that's still
correctly deferred (see `DUPLICATE_SECTIONS.md`'s "Resolution" section
for the full writeup).

**What changed:**
- `source/pages/one-person/master.html` is untouched — still the
  canonical template `master.spec.json` names, still the approved
  reference page per `CONTRIBUTING.md`.
- `source/pages/managed-office/{private-office,small-team-office,
  large-team-office,full-floor-office}/master.html` were deleted.
- `do-not-touch/source/solution/overrides/<key>.json` (4 files) replace them: each is
  a `difflib.SequenceMatcher` opcode list computed directly from the
  original duplicate file against the canonical one — never
  hand-transcribed, so there's no transcription-error risk.
- `do-not-touch/source/site_builder/mt_s_pages.py` replays a page's opcodes against
  the canonical file at build time to reconstitute its full HTML.
- `do-not-touch/source/site_builder/pipeline.py`'s `PAGES` loop now calls that for
  these 4 keys instead of reading a file; everything downstream (CSS
  assembly, asset extraction, SEO, etc.) is unchanged.

**How this was verified before the duplicate files were deleted** (the
reverse order would have meant trusting the patches without a fallback):
1. Replayed each of the 4 patches and diffed the result against that
   page's *original* file on disk — byte-identical, all 4.
2. Ran a full `tools/build.py` rebuild with the new code active but the
   old duplicate files still present (so either code path could have
   been exercised) and diffed against a freshly-built baseline from the
   pre-change commit — byte-identical except the 2 PDFs' known
   timestamp non-determinism.
3. Only then deleted the 4 duplicate files, rebuilt again, and diffed
   again against the same fresh baseline — still byte-identical.
4. Ran `check_links.py`, `check_noindex.py`, `check_navigation.js`,
   `validate_master_spec.py` ("Validated 11 templates, 52 sections, 44
   routes"), `tools/template_impact.py --family MT-S`, and
   `tools/generate_migration_report.py` — all clean.

**What this is not:** the Stage-3 `content.json`/generic-renderer
model. The per-page patches are still HTML fragments, not structured
content, and MT-S's deeper issue — the Options section's *structure*,
not just its text, differs across instances — is unchanged and still
needs the visual-regression-backed structural audit described above
before any further unification is safe to attempt.
