# Duplicate section/template catalogue (Stage 2 point 4)

Findings from directly diffing source files, not inference from file
names. Two categories: genuine duplication (markup copied) and apparent-
but-not-actual duplication (registered once, reused correctly).

## Genuine duplication: One-Person-Office page family

5 page keys render from 5 **separate** `master.html` source files, not
one shared file:

| Page key | Route | Source file | Lines |
| --- | --- | --- | --- |
| `one-person` | `/managed-office/one-person-office/` | `source/pages/one-person/master.html` | 2,665 |
| `private-office` | `/managed-office/private-office/` | `source/pages/managed-office/private-office/master.html` | 2,665 |
| `small-team-office` | `/managed-office/small-team-office/` | `source/pages/managed-office/small-team-office/master.html` | 2,613 |
| `large-team-office` | `/managed-office/large-team-office/` | `source/pages/managed-office/large-team-office/master.html` | 2,613 |
| `full-floor-office` | `/managed-office/full-floor-office/` | `source/pages/managed-office/full-floor-office/master.html` | 2,613 |

Verified by direct diff (not assumed from the existing code comment,
which was checked and found accurate): `private-office` vs
`small-team-office`/`large-team-office`/`full-floor-office` differ in
only 78 lines each out of 2,613 — almost entirely page-specific
title/meta/copy differences, with identical CSS, structure, and even
identical embedded base64 images in the diffed-out portions. This is
real, maintained-in-parallel duplication: a change to the shared layout,
a shared bugfix, or a shared design update has to be hand-applied to all
5 files identically (`pipeline.py`'s `ONE_PERSON_STYLE_KEYS` tuple and
several `if page["key"] in ONE_PERSON_STYLE_KEYS:` branches exist
specifically to keep a few of these in sync at build time, but the
source markup itself is still duplicated 5 ways).

**This is exactly what Stage 3's MT-S (Solution master template) is
for.** `master.spec.json`'s `MT-S` family already uses
`one-person`'s `master.html` as `canonical_template_source` with
`approved_reference_page: /managed-office/one-person-office/` — the
registry already treats One-Person-Office as the canonical reference;
Stage 3 migrates the other 4 page keys onto it via data-driven content
rather than 4 separately maintained copies.

## Already consolidated (not duplicated): shared global sections

- **`GSEQ` (global shared enquiry form)** — registered once in
  `master.spec.json`, consumed by all three primary master families
  (MT-S, MT-C, MT-P) from the single
  `packages/static/forms/enquiry.html` (migrated earlier in Stage 2).
  Not duplicated per family.
- **`GSFQ` (global shared FAQ section)** — also registered once and
  shared across MT-S, MT-C, and MT-P per `master.spec.json`'s
  `ordered_section_ids` for each family.
- **Navigation and footer** — single implementation
  (`packages/static/navigation/`, `packages/static/footer/`), already
  consolidated in this stage, consumed by all 11 template families.

## Not yet assessed

A full line-by-line audit of all 52 registered sections across all 11
template families (beyond the One-Person-Office family and the two
global sections above) was not performed in this pass — that is the
scope of Stage 3's per-master migration work, where each master's
sections get examined as part of building its content-separation model.
This catalogue will grow as that work proceeds.
