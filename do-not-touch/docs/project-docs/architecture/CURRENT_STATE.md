# Current implementation audit

Source revisions: WE `d5865ca503f53ee3cc08589e2590fdba9f283b79`, Dashboard `86dcd3e71e6d466129634076769bf083dec00d8d`. Audited tracked trees, source and live reference pages.

## Stack and source map

WE is a Python/Pillow static site builder with hand-authored HTML/CSS/JS, Python section composers and Playwright/Node tests. `tools/build.py` calls `do-not-touch/source/site_builder/pipeline.py`; data: `source/data/pages.json`, `solutions.json`, `navigation.json`; components: navigation, footer, forms, cards, buttons; runtime: site lead delivery, live patches, shared modules. Build extracts inline styles/scripts and base64 media, fingerprints assets, rewrites SEO heads, writes `public/`, robots, an empty sitemap and legal routes. Homepage, Managed Office, One Person and Jayanagar use large bespoke HTML masters; several other solution pages have copied One Person masters; city, country, coworking, legal, enquiry and directories are composed in Python.

Dashboard has FastAPI/SQLAlchemy/Alembic/PostgreSQL, boto3 S3 object store, React 19/TypeScript/Vite frontend, Docker Compose/Nginx and Contabo workflows. `apps/api/app/main.py` implements auth, users, templates, pages, preview, publish, push-live, media, redirects, SEO and public endpoints. `models.py` holds users, templates, shared_content, pages, publications, redirects, media and audit_log. Migrations 0001 initial, 0002 QA fixes and 0003 template library removal exist. `official_templates.py` reads packaged `official_pages/*.html` and CSS; `template_engine.py` extracts fields and renders saved values; `dynamic_pages.py` activates immutable publications for new routes; `live_publication.py` maps fixed static targets to safe patches. `storage.py` stores templates/media in S3 compatible storage. Frontend `apps/web/src/App.tsx`, `AddPageWorkspace.tsx`, `SeoSettings.tsx` and modules implement editorial views.

## Canonical route inventory

This lists build-generated public paths, including legacy standalone legal HTML. Query filters and fragment anchors are variants of these URLs, not additional canonical pages. CMS-created dynamic paths cannot be enumerated without production database access; record an authorised export before migration.

| URL | Family | Definition |
| --- | --- | --- |
| `/` | MT-H | `source/data/pages.json` |
| `/coworking/` | MT-C | `do-not-touch/source/site_builder/pages/category.py` |
| `/coworking/access-plans/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/coworking/day-pass/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/coworking/dedicated-desk/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/emlen-legal/equal-opportunity-statement.html` | MT-L | `source/pages/legal/reference/equal-opportunity-statement.html` |
| `/emlen-legal/house-rules.html` | MT-L | `source/pages/legal/reference/house-rules.html` |
| `/emlen-legal/index.html` | MT-L | `source/pages/legal/reference/index.html` |
| `/emlen-legal/internet-access-tos.html` | MT-L | `source/pages/legal/reference/internet-access-tos.html` |
| `/emlen-legal/meeting-policy.html` | MT-L | `source/pages/legal/reference/meeting-policy.html` |
| `/emlen-legal/payment-policy.html` | MT-L | `source/pages/legal/reference/payment-policy.html` |
| `/emlen-legal/privacy-policy.html` | MT-L | `source/pages/legal/reference/privacy-policy.html` |
| `/emlen-legal/terms-of-use.html` | MT-L | `source/pages/legal/reference/terms-of-use.html` |
| `/enquiry/` | MT-E | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/equal-opportunity-statement/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/house-rules/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/internet-access-tos/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/meeting-policy/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/payment-policy/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/privacy-policy/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/legal/terms-of-use/` | MT-L | `do-not-touch/source/site_builder/pipeline.py` |
| `/locations/` | MT-DL | `do-not-touch/source/site_builder/pipeline.py` |
| `/locations/bangalore/` | MT-CT | `do-not-touch/source/site_builder/pipeline.py` |
| `/locations/india/` | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| `/locations/united-kingdom/` | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| `/managed-office/day-office/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/managed-office/enterprise-gcc/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/managed-office/full-floor-office/` | MT-S | `source/data/pages.json` |
| `/managed-office/large-team-office/` | MT-S | `source/data/pages.json` |
| `/managed-office/one-person-office/` | MT-S | `source/data/pages.json` |
| `/managed-office/private-office/` | MT-S | `source/data/pages.json` |
| `/managed-office/small-team-office/` | MT-S | `source/data/pages.json` |
| `/managed-office/south-bangalore/` | MT-C | `source/data/pages.json` |
| `/meeting-rooms/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/meeting-rooms/event-space/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/meeting-rooms/training-rooms/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/properties/arekere/` | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| `/properties/bannerghatta-road/` | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| `/properties/birmingham/` | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| `/properties/jp-nagar/` | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| `/solutions/` | MT-DS | `do-not-touch/source/site_builder/pipeline.py` |
| `/virtual-office/` | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| `/workspaces/` | MT-P | `source/data/pages.json` |

`/search/` is not a separate generated page: search/filter UI currently lives on the locations directory. The 404 is `source/pages/error/404.html`.

## Duplication and risks

- Dashboard `official_pages` copies WE built HTML/CSS and stores complete rendered HTML in `Publication.html`; approval can diverge from the WE renderer.
- WE has separate One Person shaped masters for private, small team, large team and full floor, plus a generic `solution.py` composer. `pipeline.py` itself comments on byte-for-byte duplicated master structure.
- Common sections and page CSS are embedded in large HTML sources and reassembled through string replacement. Enquiry, FAQs, testimonials, benefits and locations appear in multiple master sources; CSS scopes and inline scripts overlap `source/components/`, `source/styles/` and page CSS.
- `pages.json` lists only eight pages; additional routes are emitted by Python loops. `navigation.json`, `solutions.json`, Dashboard `live_publication.CATALOGUE`, and dynamic navigation groups have overlapping route labels.
- Existing section elements have heterogeneous IDs and generally no `data-we-section`; add the new attribute behind a separate nonvisual regression gate, retaining IDs.
- WE writes a noindex/nofollow family policy and robots disallow; Dashboard SEO defaults to noindex. Never lift either without authorisation.

## Forms and delivery

`source/runtime/site.js` validates required email, posts to configured lead endpoint or opens WhatsApp fallback. `source/components/forms/enquiry.html`, brochure dialog, home and property forms, dedicated enquiry, founder CTA and location filters have page-specific interactions. Dashboard's `main.py` exposes no verified standalone lead model in `models.py`; do not claim lead management is consolidated. Trace actual ingress and retention before Stage 2.

## Existing tests and operations

WE `package.json`: build, audit, flows, link/noindex/navigation checks and Playwright browser scripts; `.github/workflows/validate.yml` builds to isolated output and tests desktop/mobile. `deploy.yml` and `ssh-preflight.yml` manage Contabo checks. Dashboard `.github/workflows/ci.yml`, `staging-smoke.yml`, `contabo-release.yml`, `dashboard-deploy.yml`, `dashboard-ssh-preflight.yml`; API tests under `apps/api/tests/`, browser smoke under `qa/`, backup/restore under `ops/contabo/`. No production DB/media inspection was performed in Stage 1.
