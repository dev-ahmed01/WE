# Hostinger KVM 4 — unified WE deployment (work in progress)

This branch consolidates the existing **Dashboard-WE** API and admin UI inside the
**WE** repository. It does not deploy or modify Contabo production. Dashboard
code was staged from the unmerged `fix/safe-module-compatibility` branch and
requires integration, security and visual regression validation before merging.

## Intended Hostinger architecture

- 1Panel controls host websites and HTTPS reverse proxies.
- Single Git checkout: `dev-ahmed01/WE` only.
- Public site built from the approved `do-not-touch` masters with `tools/build.py`.
- Admin UI and FastAPI under `apps/web` and `apps/api`.
- Postgres 16 private to Docker; object storage private to Docker.
- Admin: 1Panel proxy `admin.workspacebyemlen.co.uk` to `127.0.0.1:8081`.
- Public: 1Panel proxy `workspacebyemlen.co.uk` to `127.0.0.1:8080`.
- Configure the public form endpoint to use same-origin `/api/leads` when ready.

## Module contract

Change the relevant `function/**_function.py` file and its companion template.
Regenerate `function/modules.manifest.json` with:

```bash
python3 function/_system/export_manifest.py
python3 apps/api/cms_pg_views.py --manifest function/modules.manifest.json --check
```

Commit function files and the generated manifest together. The API image
regenerates its local copy during build. The one-shot `migrate` service runs
Alembic and then transactionally synchronizes `public.modules` plus the
`cms` schema views. A module's admin fields become *named, typed columns in a
read-only PostgreSQL view* (not newly added physical base-table columns).
Each page remains **one row** in `public.module_pages`; its field values
remain authoritative in `values` JSON, avoiding redundant content copies.
Repeaters are JSONB columns. `cms.pages` exposes static/singleton pages,
`cms.leads` exposes the submissions, and `cms.all_pages` lists all pages.
Use the authenticated admin API for writes; generated views are inspection-only.

## Fresh KVM setup (do not perform until release gate passes)

1. Preserve an encrypted, independently restorable export of the Contabo data.
   A fresh content database need not import those records; do not delete them.
2. Install Ubuntu 24.04 with Docker and 1Panel; keep ports 5432 and 9000 closed.
3. Clone **WE only** on the new host, checkout the approved release commit.
4. Copy `env.hostinger.example` to a private `.env` file and generate random,
   distinct secrets (URL-encode database password if necessary).
5. Run `docker compose -f compose.hostinger.yaml build`, inspect the migration
   and preview output, then launch `docker compose -f compose.hostinger.yaml up -d`.
6. Verify `/api/health/ready`, authentication, leads, PostgreSQL views,
   content round-trip, and page template parity before moving DNS.
7. Configure off-server encrypted backups of PostgreSQL and uploaded objects.
   Run a restore drill, then monitor after DNS cutover.

## Release blocker — approved public rendering

**Do not deploy this branch or point production domains at it yet.** The
existing `/api/modules/{name}/pages/{id}/publish` route still produces generic
HTML and stores its publication in PostgreSQL. It does **not** write an approved
WE master-template page into the public webroot. Until a design-matched renderer,
route mapping, atomic publication/rollback and tests are implemented, this is a
staging architecture, not a completed push-to-live implementation. The public
container will continue to serve the existing approved WE build. Do not claim
that saved CMS edits are visible publicly.

The app already has tests; run API and frontend suites, then website visual and
form tests before cutover. Do not merge experimental PR #66 into an existing
Contabo production deployment without its original release gates.
