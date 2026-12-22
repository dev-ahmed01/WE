# Publishing flow

**Current static route:** WE builds HTML to `public/` from masters, composers and data; Contabo serves it. Dashboard saves template snapshot, fields and page values, creates an immutable `Publication`, and `push-live` produces target-specific safe patches. WE `source/runtime/live-publication.js` fetches same-origin `/_we_live/{target}` and applies allowed text/src/href after load. The gateway and caches are described in `ops/contabo/we-cms-bridge.sh` and deployment configs. Full layout/repeater changes cannot use patch mode.

**Current new route:** Dashboard `dynamic_pages.py` accepts approved master-backed pages, stores HTML publication and activates an entry in `SharedContent(cms_site_dynamic_routes)`; public route resolves activated version. `navigation.js` and footer directory fetch active CMS route data. Existing publication HTML remains immutable.

**Target:** (1) WE CI builds a signed/digested, immutable renderer and schema release; (2) Dashboard imports only manifest, schemas and compiled assets, checks template version compatibility; (3) editor creates content instance/SEO under pinned version; (4) preview uses that renderer; (5) publish stores immutable content+SEO+renderer digest and validates route conflicts; (6) activate route and navigation/footer catalogue atomically; (7) site serves the pinned output; (8) rollback selects previous publication and renderer. Keep noindex on every output and gateway response.

Preserve redirects, slugs, media object keys and historical HTML; no Stage 1 database or deployment changes. Source of truth for current routes is `master.spec.json.routes`; dynamic production instances need a separate DB inventory.
