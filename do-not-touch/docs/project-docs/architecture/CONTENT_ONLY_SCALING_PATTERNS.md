# Content-only scaling: what already exists, named honestly

This is the registry `master.spec.json` doesn't yet have words for. It's
written once here instead of being re-discovered by the next person (or
developer) who goes looking for "how do I add a new location / category page
without touching a template."

There are, right now, three different mechanisms doing "add a page by
adding data, not by duplicating a template" — built independently, at
different times, never cross-referenced:

## 1. MT-S overrides (`do-not-touch/source/solution/overrides/*.json`)

Private Office, Small Team Office, Large Team Office and Full Floor Office
are diff-opcode patches against the canonical `one-person/master.html`,
replayed at build time by `mt_s_pages.py::materialize()`. Adding a 5th
One-Person-Office-family variant means writing a new override file, not a
new master.html. This was Stage 3 work and is already verified (byte-level
rebuild diff, `docs/architecture/MIGRATION_MAP.md`).

## 2. `compose_property()` (the 4 non-Jayanagar location pages)

`do-not-touch/source/site_builder/pages/property.py::compose_property()` builds
JP Nagar, Bannerghatta Road, Arekere and Birmingham by assembling **MT-S's
own registered section functions** (`solution_consultation` = SSCN,
`solution_benefits_detail` = SSBN, `solution_steps` = SSST,
`solution_locations` = SSLO, `solution_enquiry`/`solution_faq` = the
shared GSEQ/GSFQ) plus one section that's genuinely new and not registered
anywhere: `property_hero()`, a condensed hero distinct from Jayanagar's own
registered `PSHR`. As of this change, the roster of which locations exist
is data (`do-not-touch/source/property/content/locations.json`), not code — see
`UNIFIED_TEMPLATE_SYSTEM_PLAN.md` Phase 1.

**Correction to earlier Stage/Phase-1 drafts of this plan:** these 4 pages
are not "MT-P instances" in the sense `master.spec.json`'s MT-P entry
describes (Jayanagar's fuller `PSHR/PSGL/PSAB/PSHL/PSAM/PSLO/PSSO/PSLM/
PSTE/GSEQ/GSFQ` section set). They're a second, lighter shape that
happens to be registered under the same family ID. `master.spec.json`'s
schema assumes one section shape per family (`validate_master_spec.py`
checks `ordered_section_ids` once per template, not per route), so this
genuinely isn't representable in the spec without a schema change. That
schema change (a per-route section-shape override, or a new concept for
"family reuses another family's sections") is real design work, scoped
here but **not done in this pass** — the registered routes for all 4
pages are already correct (`family: MT-P`), which is what
`validate_master_spec.py` actually checks today.

## 3. `compose_category()` (the `/coworking/` category overview)

`do-not-touch/source/site_builder/pages/category.py::compose_category()` does the
exact same thing as `compose_property()` — same section functions, same
pattern — for the `CATEGORIES` data list (currently one entry,
`coworking`). Per that file's own header comment, this was a deliberate,
narrow addition: Managed Offices' own category page
(`/managed-office/south-bangalore/`, MT-C's actual registered
`approved_reference_page`) is explicitly **not** touched by this
mechanism and stays bespoke. Adding a second `CATEGORIES` entry (say, a
"Virtual Office" or "Meeting Rooms" overview page, if one didn't already
have its own dedicated solution page) is a content-only addition today,
exactly like adding a location.

## What's genuinely still a gap

**MT-C's actual master** (`/managed-office/south-bangalore/`) has no
scaling mechanism at all — it's one bespoke page. If the business ever
needs a second Managed-Office-category location (a "North Bangalore"
equivalent), that page would currently have to be hand-built or
duplicated. Building a real content/template split for it requires the
same per-section content modeling `do-not-touch/source/templates-manifests.md` already flags as
blocked on visual-regression tooling that needs a real browser environment to run -- doing it
by hand, unverified, on an approved reference page risks silently
changing live Managed Office markup, which `CONTRIBUTING.md` explicitly
requires approval for. This is carried forward as open work, not
attempted here.

**`property_hero()` and `category_services()`/`landing_highlights()`**
(the genuinely page-type-specific pieces, as opposed to the reused MT-S
sections) are not yet registered as sections in `master.spec.json` or
modeled into `do-not-touch/source/dynamic/`. Same reasoning as
`do-not-touch/source/dynamic/README.md` already gives for not fabricating
placeholder schemas: real content modeling, not done here, flagged for
follow-up.
