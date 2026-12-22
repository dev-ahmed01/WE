# Stage 7 — Production Migration & Go-Live Readiness Report

Scope: the 12-phase production-migration/go-live specification supplied
for Stage 7, covering both `WE` (this repo) and `Dashboard-WE`. Per the
spec's own final acceptance criteria, this report distinguishes
**completed**, **blocked**, and **unverified** items explicitly, and
does not claim anything is live or working that wasn't actually
exercised.

This sandbox has no real Contabo VPS credentials, no production
database, no deployed staging stack, and (as established in Stage 7.2
below) no working browser engine. Everything achievable without that
access was done and verified in this environment; everything that
genuinely requires it is reported as **blocked**, not simulated.

## Summary table

| # | Phase | Status |
|---|-------|--------|
| 1 | Architecture review | **Completed** |
| 2 | Visual regression | **Blocked** (no browser engine in this sandbox) |
| 3 | Functional regression | **Completed**, with one unexplained finding |
| 4 | Scalability testing (10/50/100 pages) | **Completed** |
| 5 | Database migration validation (dry run) | **Completed**, with a documented methodological limit |
| 6 | Production backup | **Blocked** (no production infra) |
| 7 | Contabo staging deployment | **Blocked** (no Contabo credentials) |
| 8 | End-to-end staging acceptance | **Blocked** (depends on #7) |
| 9 | Production deployment sequence | **Blocked** (no production access; requires explicit approval regardless) |
| 10 | CI/CD improvements | **Completed**, one gap flagged as a recommendation |
| 11 | Production verification | **Blocked** (depends on #7–#9) |
| 12 | Final documentation | **Completed** (this report + existing docs) |

---

## 7.1 — Architecture review

Verified against the existing `docs/architecture/` documentation set
(produced in earlier stages) plus fresh checks run in this session:

- **Navigation/footer, global sections (GSEQ/GSFQ), and the One-Person-
  Office master family are already consolidated** — confirmed both by
  the existing `DUPLICATE_SECTIONS.md` audit and by a clean
  `npm run check` (navigation OK for mega menus, CTAs, category cards,
  enquiry content) run in this session.
- **Design-token adoption outside the solution-family pages is a known,
  already-documented, intentionally-deferred scope boundary**, not a
  new gap: `MIGRATION_MAP.md` and `packages/design-system/README.md`
  explicitly say broader adoption was deferred. Confirmed in this
  session that 4 hand-authored masters (`404.html`,
  `managed-office/master.html`, `home/master.html`,
  `one-person/master.html`) still inline their own `:root` custom
  properties rather than importing `packages/design-system/tokens.css`
  (which *is* correctly wired into `packages/site_builder/pipeline.py`
  for the shared-renderer/solution-family pages).
- **`data-we-section` attribute coverage**: genuinely absent from all 5
  hand-authored master HTML files today (`grep -rc "data-we-section"
  source/pages/*/master.html` → 0 for all). This is consistent with
  `AGENTS.md`'s framing of it as an in-progress, carefully-staged
  rollout, not a surprise. `tools/validate_master_spec.py` passes clean
  regardless ("Validated 11 templates, 52 sections, 44 routes"),
  confirming the single-master-spec mechanism works independent of this
  attribute.
- **Open gaps (not new, but worth restating as the two items still
  without a resolution plan)**:
  - **G1**: the two-tier publish/live-push model (CMS "publish" vs. the
    separate live-patch mechanism) is still an open product question —
    whether these should converge is a decision for the client, not an
    engineering task.
  - **G2**: `Dashboard-WE`'s `official_templates.OFFICIAL_PAGES` /
    `live_publication.CATALOGUE` and this repo's
    `source/data/pages.json` + page composers remain hand-duplicated,
    unversioned route lists (`AGENTS.md` on both sides already documents
    this as a two-repo-change risk). No cross-repo contract versioning
    exists yet — a structural change on either side fails loudly on the
    next manual refresh, but gives no earlier warning.
- **Domain consistency**: `workspacebyemlen.co.in` (a stray wrong
  default, confirmed by the client not to be a real second domain) has
  been removed from both repos' source defaults, `.env.example` files,
  docs, the image-URL allowlist, and test fixtures. Verified via
  exhaustive grep that no reference remains anywhere in either repo.

## 7.2 — Visual regression

**Blocked.** `npx playwright install chromium` fails in this sandbox
with a 403 from the outbound network allowlist (`cdn.playwright.dev`
is not reachable), which blocks `npm run test:browser` entirely. The
cloud browser available to this session cannot reach `localhost`
addresses, so it cannot be pointed at a locally built, unreleased
version of the site either — it could only reach the real public
internet, which wouldn't validate anything from this stage.

A genuine prior visual baseline exists at
`docs/architecture/visual-baseline/` (9 screenshots from an earlier
stage), but nothing in this session could generate new screenshots to
diff against it.

No changes made in Stages 4–7 (database/API work, publishing status,
the domain-default fix) touch rendered markup or CSS, so there is
nothing visually new to regress in principle — but that is a reasoned
expectation, not a verified result. **Recommendation**: before any real
production cutover, run `npm run test:browser` and a screenshot diff
against `docs/architecture/visual-baseline/` on a machine with network
access to Playwright's CDN (a developer workstation or a GitHub Actions
runner — confirmed in this session that `validate.yml` already does
exactly this and currently passes in real CI, see 7.3).

## 7.3 — Functional regression

**Completed**, via:
- `Dashboard-WE`: full `pytest` suite, **128 passed, 1 skipped** (same
  count before and after the domain-default fix).
- `Dashboard-WE`: `npm run build` (apps/web) — clean.
- `WE`: `npm run check` (`check_links.py`, `check_noindex.py`,
  `check_navigation.js`) — all green.
- `WE`'s own CI (`validate.yml`) already runs a full Playwright
  browser-based navigation suite on every push/PR, on a runner with
  real network access — this is the functional/browser coverage this
  sandbox cannot provide locally (see 7.2).
- A genuine database migration-chain dry run (see 7.5).

**One unexplained finding, flagged honestly rather than dismissed:**
opening a real pull request against `Dashboard-WE` to validate the new
CI step (7.10) also triggered `staging-smoke.yml` for the first time on
this branch. Its `staging` job failed with
`AssertionError: Category, Solution, Property, Legal and Shared
Components must be visible`, preceded in the log by
`curl: (7) Failed to connect to 127.0.0.1 port 8000` and `port 5173`
— consistent with the backend/frontend dev servers not being up yet
when the smoke script ran, rather than a confirmed application
regression. This was not investigated further (out of scope for this
pass) and is **not** caused by anything changed in this stage — the
PR that surfaced it only touched the CI workflow's `backend` job. See
PR dev-ahmed01/Dashboard-WE#37. **Recommendation**: re-run
`staging-smoke.yml` (or investigate its startup sequencing/timeouts)
before relying on it as a release gate.

## 7.4 — Scalability testing (10 / 50 / 100 pages)

**Completed.** Ran a standalone `TestClient`-based scalability script
against `Dashboard-WE`'s API (fresh sqlite DB, faked object storage),
creating, editing and publishing pages up to cumulative totals of 10,
50 and 100, timing key endpoints at each checkpoint:

| Pages | Create+publish (per page) | `/api/templates` | `/api/publishing/status` | `/api/overview` |
|---|---|---|---|---|
| 10 | 731 ms | 40 ms | 86 ms | 9 ms |
| 50 | 692 ms | 43 ms | 133 ms | 9 ms |
| 100 | 643 ms | 29 ms | 194 ms | 9 ms |

- **Template count stayed fixed at 14 throughout** — directly confirms
  the required property that no new master-template implementations
  are created as page count grows.
- Per-page create+publish time does **not** grow with scale (if
  anything it improves slightly) — no evidence of an O(n²) blowup.
  Caveat: this harness does 3 sequential HTTP round-trips per page
  through an in-process ASGI test client with sqlite and faked object
  storage, so the absolute per-page time is not a production
  benchmark — only the *shape* (flat, not growing) is the meaningful
  result here.
- **`GET /api/publishing/status` grows roughly linearly with page
  count** (86 ms → 133 ms → 194 ms at 10/50/100 pages). This endpoint
  has no pagination and iterates every page on each call. At 100 pages
  it's still fast, but this is a concrete, data-backed finding worth
  tracking — if the client expects to reach several hundred pages,
  this endpoint is the first place to add pagination or caching.
  **No change was made to it in this stage** — this is reported as a
  finding, not fixed, since it's working correctly today.
- DB file size reached ~56.7 MB at 100 pages (sqlite, this test
  environment only) — not meaningful for production sizing (production
  uses Postgres + S3/MinIO for media), included only as a shape-of-
  growth data point.

## 7.5 — Database migration validation (dry run)

**Completed**, with an honest methodological limit stated up front:
`0001_initial.py` uses `Base.metadata.create_all` against *today's*
`app/models.py` (already documented in `Dashboard-WE/AGENTS.md`: "later
migrations cannot assume a clean historical baseline"). That means this
sandbox has no way to faithfully reproduce a true historical
pre-existing-production-database upgrade (there is no historical
snapshot of `models.py` from before migrations `0004`/`0005` existed).
What **was** validated, genuinely:

- Seeded one representative row into every table (`User`, `Template`,
  `Page`, `Publication`, `Redirect`, `Media`, `AuditLog`,
  `SharedContent`, `LeadSubmission`, `TemplateRevision`).
- Snapshotted row counts and a content hash, re-ran `alembic upgrade
  head` against the already-migrated, now-populated database, and
  re-snapshotted.
- **Result: identical row counts and identical content hash after
  re-running migrations to head** — confirms the migration chain is
  safe to re-run against populated data (idempotent), which is the
  property each migration's own guard is supposed to provide.
- This check was also promoted into real CI (see 7.10) and passed in
  an actual GitHub Actions run, not just locally.

**Spec requirement "do not proceed if data cannot be mapped safely":**
nothing in this validation found an unsafe mapping — but this
validation did not and could not include a true historical production
dataset, so it does not by itself clear a real production migration.
**Recommendation**: before a real production cutover, take a read copy
of the actual production database and run `alembic upgrade head`
against it (not a synthetic seed) to confirm compatibility with real,
historical data shapes.

## 7.6–7.9, 7.11 — Backup, Contabo staging, end-to-end staging acceptance, production deployment sequence, production verification

**Blocked**, explicitly, for lack of real infrastructure access in this
sandbox:
- No Contabo VPS credentials or SSH access.
- No production database (Postgres) or production object storage
  (MinIO/S3) to back up or restore.
- No deployed staging stack to run the end-to-end acceptance workflow
  (create → edit → publish → push-live → enquiry → lead → rollback →
  redeploy-persistence) against.
- The spec's own item 9 requires "explicit approval before any
  production database migration, irreversible cleanup or production
  cutover" — none of that was attempted, consistent with that
  requirement and with this environment's own constraints.
- Per item 11's own instruction — "do not report that the website is
  live merely because containers are running" — nothing is reported as
  live or verified here, because nothing was deployed from this
  session.

**What exists and is ready for a developer/operator with real Contabo
access**: `ops/contabo/DEPLOY.md`, `ops/CONTABO_SHARED_VPS.md`, and the
encrypted paired SQL+S3 backup/restore tooling referenced in
`Dashboard-WE/AGENTS.md` — all pre-existing, all domain-corrected in
this stage (7.10's domain-default fix touched both docs), neither
re-verified end-to-end here since that requires the real VPS.

## 7.10 — CI/CD improvements

**Completed**, scoped to a genuinely verified gap rather than
speculative additions:

- **Master-spec validation, template/schema validation (via Pydantic
  request/response models), dependency audits (`pip-audit`, `npm
  audit`), Docker build + smoke test, and a real Playwright browser
  suite were already present** in both repos' existing workflows
  (`validate.yml` in WE; `ci.yml` in Dashboard-WE) before this stage —
  confirmed by reading them, not assumed.
- **Gap found and fixed**: the backend test suite bootstraps its schema
  via `Base.metadata.create_all` (by design — see `AGENTS.md`), which
  means CI never actually ran `alembic upgrade head` end to end. Added
  a CI step (`Dashboard-WE/.github/workflows/ci.yml`) that runs the
  real migration chain against a fresh database, asserts all 10
  expected tables exist, and re-runs it to confirm idempotency.
  **Verified in a real GitHub Actions run** (PR
  dev-ahmed01/Dashboard-WE#37, `backend` job: success), not just
  locally.
- **Required-check gating**: checked branch protection on both repos.
  - `WE` is a **private** repo on a GitHub plan tier that does not
    support branch protection at all (`HTTP 403: Upgrade to GitHub Pro
    or make this repository public to enable this feature`). This is a
    plan-tier limitation, not something fixable in-repo.
  - `Dashboard-WE` is **public** and branch protection is available,
    but **none is currently configured on `main`** (`HTTP 404: Branch
    not protected`). This was **not** changed in this stage — enabling
    required status checks changes how the whole team merges, which is
    a repo-governance decision for the client to make, not something to
    apply unilaterally. **Recommendation**: once the client confirms,
    enable required status checks for the `backend` and `frontend`
    jobs on `Dashboard-WE`'s `main` branch (`gh api
    repos/dev-ahmed01/Dashboard-WE/branches/main/protection -X PUT ...`
    or the GitHub UI).
- "**Content publishing from the admin dashboard must remain
  independent of software deployment workflows**" — verified
  architecturally, not just assumed: `Dashboard-WE`'s publish/live-push
  path (`live_publication.py`) patches already-deployed WE pages
  directly via the CMS's own database and object storage; it does not
  invoke, depend on, or wait for any GitHub Actions workflow in either
  repo. Confirmed by reading the publish/live-patch code path — no
  workflow-dispatch or CI calls exist in that code.

## 7.11 — Production verification

**Blocked** — see 7.6–7.9 above. No deployment was attempted from this
session, so there is nothing to verify, and per the spec's own
instruction this is reported as blocked rather than inferred from
anything indirect (container status, commit success, etc.).

## 7.12 — Final documentation

**Completed**, via this report plus the pre-existing documentation set
it draws on and cross-references:
`ARCHITECTURE.md`, `TEMPLATE_REGISTRY.md`, `SECTION_REGISTRY.md`,
`RENDERER_INTEGRATION.md`, `PUBLISHING_FLOW.md`, `DESIGN_SYSTEM.md`,
`MIGRATION_MAP.md`, `MIGRATION_REPORT.md`, `DUPLICATE_SECTIONS.md`,
`CONTENT_ONLY_SCALING_PATTERNS.md`, `UNIFIED_TEMPLATE_SYSTEM_PLAN.md`
(this repo) and `README.md`, `AGENTS.md`,
`docs/approved-cms-library.md`, `qa/V11_REMEDIATION.md`,
`ops/contabo/DEPLOY.md`, `ops/CONTABO_SHARED_VPS.md` (`Dashboard-WE`).

**"How a future developer locates and modifies a section without
redesigning individual pages"** (spec's explicit ask) — already
answered by the existing docs, cross-referenced here for discoverability:
1. Check `SECTION_REGISTRY.md` and `TEMPLATE_REGISTRY.md` (this repo)
   for whether the section is already a registered, reusable
   component.
2. If it's one of the three global content modules (Form, Experience,
   Reviews) or lives on an already-`data-we-section`-tagged route, edit
   it through `Dashboard-WE`'s CMS editor or `live_publication.py`'s
   patch mechanism — no code change or redeploy needed.
3. If it's one of the 5 hand-authored master pages without
   `data-we-section` yet (404, managed-office, home, one-person),
   follow `AGENTS.md`'s rule: edit `source/` or
   `packages/site_builder/`, never generated `public/`, then
   `npm run build`.
4. Run `python3 tools/validate_master_spec.py` and `npm run check`
   before committing, exactly as `validate.yml` does in CI.

## Final acceptance

Per the spec's own criteria: this report distinguishes completed
(7.1, 7.3, 7.4, 7.5, 7.10, 7.12), blocked (7.2, 7.6, 7.7, 7.8, 7.9,
7.11), and flags one unexplained-but-likely-environmental finding
(the `staging-smoke.yml` failure under 7.3) rather than claiming it
away. Nothing here claims the production site is live, migrated, or
verified beyond what was actually run and shown above. The blocked
items all require real Contabo/production access this sandbox does
not have, and the spec's own item 9 requires explicit client approval
before any of them proceed regardless.
