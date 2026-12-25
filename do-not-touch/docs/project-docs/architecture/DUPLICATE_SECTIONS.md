# Duplicate section/template catalogue (Stage 2 point 4)

Findings from directly diffing source files, not inference from file
names. Two categories: genuine duplication (markup copied) and apparent-
but-not-actual duplication (registered once, reused correctly).

## Resolved: One-Person-Office page family

**Update:** this duplication has been removed. See "Resolution" below.
The findings that followed are kept for history/provenance.

5 page keys used to render from 5 **separate** `master.html` source
files, not one shared file:

| Page key | Route | Former source file | Lines |
| --- | --- | --- | --- |
| `one-person` | `/managed-office/one-person-office/` | `source/pages/one-person/master.html` (still exists — canonical) | 2,665 |
| `private-office` | `/managed-office/private-office/` | `source/pages/managed-office/private-office/master.html` (removed) | 2,665 |
| `small-team-office` | `/managed-office/small-team-office/` | `source/pages/managed-office/small-team-office/master.html` (removed) | 2,613 |
| `large-team-office` | `/managed-office/large-team-office/` | `source/pages/managed-office/large-team-office/master.html` (removed) | 2,613 |
| `full-floor-office` | `/managed-office/full-floor-office/` | `source/pages/managed-office/full-floor-office/master.html` (removed) | 2,613 |

Verified by direct diff (not assumed from the existing code comment,
which was checked and found accurate): `private-office` vs
`small-team-office`/`large-team-office`/`full-floor-office` differed in
only 78 lines each out of 2,613 — almost entirely page-specific
title/meta/copy differences, with identical CSS, structure, and even
identical embedded base64 images in the diffed-out portions. This was
real, maintained-in-parallel duplication: a change to the shared layout,
a shared bugfix, or a shared design update had to be hand-applied to all
5 files identically (`pipeline.py`'s `ONE_PERSON_STYLE_KEYS` tuple and
several `if page["key"] in ONE_PERSON_STYLE_KEYS:` branches still exist
specifically to keep a few of these in sync at build time — that part
is unchanged — but the full-page source markup was duplicated 5 ways).

### Resolution

`one-person/master.html` remains exactly as it was — it's the approved
reference page (see `CONTRIBUTING.md`) and `master.spec.json`'s
`canonical_template_source` for MT-S, and this change does not touch it.

The other 4 page files were replaced with
`do-not-touch/source/solution/overrides/<key>.json` — a `difflib.SequenceMatcher`
opcode list computed **directly from the original duplicate file against
the canonical template**, not hand-transcribed. At build time,
`do-not-touch/source/site_builder/mt_s_pages.materialize(key)` replays those
opcodes against the live canonical file and hands the result to the
exact same per-page processing every other page goes through
(`pipeline.py`'s `PAGES` loop); nothing downstream of that line changed.

This does not attempt the larger "options section has a different
structure, not just different text" unification that would be needed to
truly merge all 5 pages' *markup* into one (that's still a real
structural-divergence job, and still needs visual-regression tooling
that would need a real browser environment to run -- see `MIGRATION_MAP.md`). What it does
remove is the duplicate *source files*: there are no longer 5 separately
hand-maintained ~2,600-line copies to keep in sync, and the safety
margin is as strong as a check gets — verified before deletion:
- Each patch was replayed and diffed against its original source file:
  byte-identical, all 4.
- A full site rebuild (`tools/build.py`) was diffed against a freshly
  built pre-change baseline: byte-identical except the 2 PDFs' known
  timestamp non-determinism (same exception as every prior stage's
  verification).
- `check_links.py`, `check_noindex.py`, `check_navigation.js`,
  `validate_master_spec.py`, `tools/template_impact.py`, and
  `tools/generate_migration_report.py` all ran clean afterward.

## Already consolidated (not duplicated): shared global sections

- **`GSEQ` (global shared enquiry form)** — registered once in
  `master.spec.json`, consumed by all three primary master families
  (MT-S, MT-C, MT-P) from the single
  `do-not-touch/source/static/forms/enquiry.html` (migrated earlier in Stage 2).
  Not duplicated per family.
- **`GSFQ` (global shared FAQ section)** — also registered once and
  shared across MT-S, MT-C, and MT-P per `master.spec.json`'s
  `ordered_section_ids` for each family.
- **Navigation and footer** — single implementation
  (`do-not-touch/source/static/navigation/`, `do-not-touch/source/static/footer/`), already
  consolidated in this stage, consumed by all 11 template families.

## Not yet assessed

A full line-by-line audit of all 52 registered sections across all 11
template families (beyond the One-Person-Office family and the two
global sections above) was not performed in this pass — that is the
scope of Stage 3's per-master migration work, where each master's
sections get examined as part of building its content-separation model.
This catalogue will grow as that work proceeds.
