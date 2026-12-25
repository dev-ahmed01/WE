# Architecture and ownership

Baseline: WE main tree `d5865ca503f53ee3cc08589e2590fdba9f283b79`; Dashboard-WE main `86dcd3e71e6d466129634076769bf083dec00d8d` (22 Dec 2026). This stage adds a declarative registry and documentation only.

```mermaid
flowchart TD
 WE["WE: source masters, sections, renderer, contracts"] --> Release["Immutable renderer release: version + digest"]
 Release --> CMS["Dashboard-WE: validates editorial page instance"]
 CMS --> Publish["Approved immutable publication + route activation"]
 Publish --> Gateway["Same-origin public read endpoint"]
 WE --> Site["Static website and dynamic route shell"]
 Gateway --> Site
```

**Present:** `do-not-touch/source/site_builder/pipeline.py` compiles `source/pages`, shared components and Python composers into disposable `public/`; `source/runtime/live-publication.js` applies allowlisted text/src/href patches to existing static routes. The admin also stores complete HTML snapshots and renders new CMS routes independently. Both paths must coexist until a versioned release can replace copied masters safely.

**Target contract:** WE publishes immutable `renderer_version`, `renderer_digest`, `schema_version`, template and section manifest, compiled assets and a trusted render service/package. Dashboard pins these values on drafts and publications and persists only content, SEO, route, asset references and publication history. Preview and publish invoke the same pinned WE renderer. Reject unknown fields, missing required sections and incompatible major versions before activation; retain the previous release for rollback. No runtime eval or admin-side arbitrary template HTML.

**Boundaries:** WE: `source/pages/`, `source/components/`, `source/styles/`, `source/runtime/`, `do-not-touch/source/site_builder/`, `master.spec.json`, `contracts/`. Dashboard: `apps/api/app/models.py`, `main.py`, `storage.py`, `dynamic_pages.py`, `live_publication.py`, `apps/web/src/`, Alembic. Admin's `official_pages/` and `official_templates.py` are transitional duplicates.

Changes to shared contracts require coordinated, tested releases of both repositories. Current registry version 1.0.0 is descriptive; runtime wiring is a later stage.
