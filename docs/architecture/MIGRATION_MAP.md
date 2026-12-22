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
