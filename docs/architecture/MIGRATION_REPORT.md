# Migration report

Generated from `master.spec.json` (spec 1.0.0, revision `d5865ca503`) and `source/data/pages.json` by `tools/generate_migration_report.py`. Re-run after any change to either file -- do not hand-edit this report.

## Every page, its master template, and section dependencies

| Page key | Route | Master template | Sections (ordered) | Status |
| --- | --- | --- | --- | --- |
| `home` | `/` | MT-H | HSHR, HSCL, HSSO, HSLM, HSLO, HSTE, GSEQ, GSFQ | Not migrated this stage (home page; single instance, not a Stage 3 target family) |
| `workspaces` | `/workspaces/` | MT-P | PSHR, PSGL, PSAB, PSHL, PSAM, PSLO, PSSO, PSLM, PSTE, GSEQ, GSFQ | Registry + templates/ manifest only. Single page instance (Jayanagar); same status as MT-C. |
| `category` | `/managed-office/south-bangalore/` | MT-C | CSHR, CSHL, CSSL, CSOT, CSLM, CSBN, GSEQ, GSFQ | Registry + templates/ manifest only. Single page instance (south-bangalore); content-separation data model defined (contracts/content.schema.json) but no content.json instance extracted yet. |
| `one-person` | `/managed-office/one-person-office/` | MT-S | SSHR, SSVL, SSOP, SSCN, SSBN, SSST, SSLO, GSEQ, SSTE, GSFQ | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |
| `private-office` | `/managed-office/private-office/` | MT-S | SSHR, SSVL, SSOP, SSCN, SSBN, SSST, SSLO, GSEQ, SSTE, GSFQ | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |
| `small-team-office` | `/managed-office/small-team-office/` | MT-S | SSHR, SSVL, SSOP, SSCN, SSBN, SSST, SSLO, GSEQ, SSTE, GSFQ | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |
| `large-team-office` | `/managed-office/large-team-office/` | MT-S | SSHR, SSVL, SSOP, SSCN, SSBN, SSST, SSLO, GSEQ, SSTE, GSFQ | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |
| `full-floor-office` | `/managed-office/full-floor-office/` | MT-S | SSHR, SSVL, SSOP, SSCN, SSBN, SSST, SSLO, GSEQ, SSTE, GSFQ | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |

## Template family status (Stage 3)

| Family | Name | Approved reference page | Status |
| --- | --- | --- | --- |
| MT-H | Home | `/` | Not migrated this stage (home page; single instance, not a Stage 3 target family) |
| MT-S | Solution | `/managed-office/one-person-office/` | Registry + templates/ manifest only. Content-separation NOT done: the 5 page instances (one-person, private-office, small-team-office, large-team-office, full-floor-office) are still 5 separately-maintained master.html files -- see docs/architecture/DUPLICATE_SECTIONS.md. Safe unification requires a structural content-divergence audit (the 'options' section layout differs between instances, not just text) that visual-regression tooling (blocked in this sandbox) is needed to verify; not attempted without it. |
| MT-C | Category | `/managed-office/south-bangalore/` | Registry + templates/ manifest only. Single page instance (south-bangalore); content-separation data model defined (contracts/content.schema.json) but no content.json instance extracted yet. |
| MT-P | Property | `/workspaces/` | Registry + templates/ manifest only. Single page instance (Jayanagar); same status as MT-C. |
| MT-CT | City | `/locations/bangalore/` | Not migrated this stage (city pages; not a Stage 3 target family) |
| MT-CN | Country | `/locations/india/` | Not migrated this stage (country pages; not a Stage 3 target family) |
| MT-E | Enquiry | `/enquiry/` | Not migrated this stage (enquiry pages; not a Stage 3 target family) |
| MT-L | Legal | `/legal/` | Not migrated this stage |
| MT-DL | Locations directory | `/locations/` | Not migrated this stage |
| MT-DS | Solutions directory | `/solutions/` | Not migrated this stage |
| MT-DR | Search directory | `/locations/` | Not migrated this stage |

## What "migrated" means here

A family is only marked as having a working renderer and content separation when both exist and were verified by a byte-identical rebuild. A `templates/<id>/template.json` manifest existing is not migration -- it is a registry mirror (see `templates/README.md`). No family in this report claims full migration; see `docs/architecture/MIGRATION_MAP.md` for exactly what was verified and what remains.
