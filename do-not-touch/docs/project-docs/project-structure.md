# Editing guide

## Master files and routes

| Page family | Canonical master / composer | Published route |
| --- | --- | --- |
| Home | `pages/home/master.html` | `/` |
| Enquiry | `pages/enquiry/enquiry-page.css` + `do-not-touch/source/site_builder/pipeline.py` | `/enquiry/` |
| Property / workspaces | `source/pages/workspaces/master.html` | `/workspaces/`, `/properties/*/` |
| Managed office | `source/pages/managed-office/master.html` | `/managed-office/south-bangalore/` |
| One-person office | `source/pages/one-person/master.html` | `/managed-office/one-person-office/` |
| Legal | `source/pages/legal/master.html`, policy fragments in the same directory | `/legal/*/` |
| City | `do-not-touch/source/site_builder/pages/city.py` | `/locations/bangalore/` |
| Country | `do-not-touch/source/site_builder/pages/country.py` | `/locations/india/`, `/locations/united-kingdom/` |
| Enquiry / directories | `do-not-touch/source/site_builder/pipeline.py` composes existing shared elements | `/enquiry/`, `/locations/`, `/solutions/` |

The four original hand-off HTML files are retained intact as `master.html` in their page folders. Their embedded styles and scripts remain part of those designs. Build-time refinements live alongside them, or in shared components when used across pages. Future extraction should preserve transformation order and stable DOM IDs, which existing interactions depend on.

`source/data/pages.json` registers the four master page outputs. Secondary routes are composed by the pipeline. This is a static HTML build, not a new JavaScript framework or workspace package installation.

`pages/` (top-level, alongside `do-not-touch/source/` and `source/`) holds the site's genuinely static, one-off pages — ones that are hand-built once and aren't expected to change the way the templated families do: `pages/home/` (the homepage's `master.html` plus its page-specific CSS/JS) and `pages/enquiry/` (the enquiry form page's CSS; its markup is composed directly in `pipeline.py`, so there's no `master.html` to edit for it). A handful of `pages/home/`'s CSS files are also reused by the enquiry, locations and city pages for shared visual treatments (the clientele logo strip, the location-discovery rail) — that reuse is read directly from `pages/home/` in those cases, not duplicated.

## Reusable components

| Change | Edit |
| --- | --- |
| Footer layout/content | `do-not-touch/source/static/footer/template.html` |
| Footer spacing, typography, responsive layout | `do-not-touch/source/static/footer/footer.css` |
| Footer icon appearance / SVG marks | `do-not-touch/source/static/footer/icons.css`, `icons.json` |
| Footer location tabs | `do-not-touch/source/static/footer/directory.js`, `directory.json` |
| Footer rendering / solution grouping | `do-not-touch/source/site_builder/components/footer.py` |
| Navigation menus | `do-not-touch/source/static/navigation/` |
| Buttons, cards, dialogs, sections, forms | Matching folder under `do-not-touch/source/static/` (see `docs/architecture/MIGRATION_MAP.md` for migration status if a component isn't there yet) |
| Form DOM transformations / lead field alignment | `do-not-touch/source/site_builder/components/forms.py` |
| Shared browser lead submission | `source/runtime/site.js` |
| Lead endpoint and app-store links | `source/runtime/config.js` |
| Solution names and canonical destinations | `source/data/solutions.json` |
| Navigation group data | `source/data/navigation.json` |

Each generated page uses the same fingerprinted footer stylesheet. Footer rules are removed from global consistency/polish styles to avoid multiple competing definitions. Legal, Contact and AI remain in one ordered stack at every breakpoint. Solutions retain all 15 links and the location directory retains its keyboard controls.

## Working conventions

- Edit canonical source, then rebuild. Do not patch generated assets by hand.
- Keep public routes, field IDs, data attributes and submission payload contracts stable.
- Put page-specific styles next to the relevant master; use `do-not-touch/source/static/` for shared, centralised components (see `docs/architecture/MIGRATION_MAP.md` for what's migrated so far).
- Reuse a renderer in `do-not-touch/source/site_builder/components/` across page families instead of copying markup into new masters.
- Keep `tools/build.py` as the stable command used by local development, GitHub Actions and Contabo. Python packages use explicit imports and share `paths.py`, including `EMLEN_SRC` handling.
- Original external policy snapshots are in `source/pages/legal/reference/`; their published `/emlen-legal/` URLs remain unchanged.
- Historical design/navigation audit documents describe prior implementation locations; use this guide for current ownership.

## Validation for this restructuring

Before the footer change, the old and reorganised builds were compared file by file: all 125 non-PDF outputs matched byte for byte. The two PDF outputs matched after removing their generated creation/modification timestamps. This confirms that relocating masters, packages, assets and runtime configuration did not change the existing website behaviour or content.

Browser regression checks cover navigation, shared footer placement, equal outer padding, Legal → Contact → AI order, solution completeness, aligned Enterprise / Virtual Office links, forms and the existing page-specific interactions. Local link and noindex checks cover the generated site.
