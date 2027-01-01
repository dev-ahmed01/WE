# Workspace by Emlen — Hostinger KVM 4 complete deployment

## One repository

The WE checkout contains the approved public site, function definitions,
React admin, FastAPI backend, Alembic, PostgreSQL contract views, Docker Compose,
automatic HTTPS and deployment workflows.

- Public website: `https://workspacebyemlen.co.uk`
- Admin: `https://admin.workspacebyemlen.co.uk`
- PostgreSQL 16 and S3-compatible object service: **Docker-private only**
- Frontend: approved `do-not-touch` templates, never generic CMS HTML
- CMS field specification: `function/**/*_function.py`
- Generated manifest: `function/modules.manifest.json` generated automatically
  at container build (no manual step)
- Data: `public.module_pages` (one row per page, typed field views), plus
  `public.lead_submissions` and immutable `module_publications`
- Public live HTML: `we-live` Docker volume, rebuilt from PostgreSQL on startup
- TLS: built-in Caddy; 1Panel is optional for managing Docker and files and
  must not run a conflicting OpenResty proxy on port 80/443. Hostinger's 1Panel template currently uses Ubuntu 26.04; both 24.04 and 26.04 are supported by the bootstrap.

## Required first-time inputs (cannot be automated without server access)

1. Purchase KVM 4 and select **Hostinger's 1Panel template (Ubuntu 26.04)** or a clean Ubuntu 24.04/26.04 VPS. Configure SSH key access for root. Do not install 1Panel's OpenResty on ports 80/443 because the WE gateway already owns these.
2. Create the GitHub environment `hostinger-production`. Add these four
   environment secrets:
   - `HOSTINGER_HOST`: VPS hostname or public IP (not a URL).
   - `HOSTINGER_SSH_PRIVATE_KEY`: SSH private key matching the Hostinger root
     account's installed **public** key. Keep it in GitHub secrets only.
   - `HOSTINGER_KNOWN_HOSTS`: verified SSH host key entry for the exact VPS IP
     or hostname; do not blindly trust a keyscan.
   - `HOSTINGER_SETUP_ENV`: a multiline secret as shown below, with a strong
     alphanumeric password (12+ characters).
3. **Existing Contabo data:** by default the first release requires a verified,
   age-encrypted, checksum-matched PostgreSQL and media export from the
   preserved Contabo source. Set these additional GitHub environment secrets:
   `CONTABO_HOST`, `CONTABO_SSH_USER` (usually `deploy`),
   `CONTABO_SSH_PRIVATE_KEY`, `CONTABO_SSH_KNOWN_HOSTS`,
   `CONTABO_BACKUP_PREFIX` (exact absolute backup stem, without the
   `.database.dump.age` suffix), and `CONTABO_BACKUP_AGE_IDENTITY`
   (matching private recovery identity). GitHub verifies and transfers the
   encrypted pair; the KVM decrypts and imports into a **new, empty** database
   and object bucket before Alembic runs. No source files are overwritten.
4. Set the public and admin DNS A records to the new VPS only after checking
   the migrated content, admin login, leads and media. Keep the original
   Contabo stack and backups available for rollback.

**A migration is not complete just because the fresh-install test passes.**
The source must be quiesced for a consistent final export; older backup pairs
may omit leads or content submitted later. DNS cutover is intentionally
separate from the automatic application build.

```dotenv
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=REPLACE_WITH_LONG_RANDOM_ALPHANUMERIC_PASSWORD
TLS_CONTACT_EMAIL=admin@example.com
PUBLIC_DOMAIN=workspacebyemlen.co.uk
ADMIN_DOMAIN=admin.workspacebyemlen.co.uk
# Default: require verified Contabo data import on first KVM release.
WE_INITIAL_DATA_MODE=contabo
# Only for an explicitly approved EMPTY new installation (never a move):
# WE_INITIAL_DATA_MODE=fresh
# Optional encrypted off-server restic backups (highly recommended):
# RESTIC_REPOSITORY=s3:https://s3.example.com/bucket/WE
# RESTIC_PASSWORD=UNIQUE_LONG_BACKUP_ENCRYPTION_KEY
# AWS_ACCESS_KEY_ID=...
# AWS_SECRET_ACCESS_KEY=...
```

Do not commit the actual config file, user keys, tokens or credentials. GitHub
Actions transfers the setup file over pinned SSH, and the server generates
distinct PostgreSQL, JWT and storage secrets with `openssl rand`, stores them
in `/opt/apps/WE/.env` (owner-only), and removes the initial secret file.
Later releases preserve those credentials, so no repeated setup is necessary.

## From merge to running site — automated

Once PR #122 is reviewed and merged, every push to WE `main` triggers
`.github/workflows/unified-cms.yml`:

1. Compile functions, regenerate CMS manifest, validate PostgreSQL columns.
2. Run FastAPI, admin frontend and public website tests.
   Validate the KVM first-install secret script and replay a mock age-encrypted
   Contabo SQL+object backup into an empty Docker target.
3. Build **all** Hostinger images and start an isolated PostgreSQL + storage
   instance. Migrate/seed real pages and test login, drafts, live publish,
   dynamic page route, rollback and enquiries.
4. Only on passing checks: SSH to the pinned VPS, install Docker and backups if
   necessary, transfer a private archive of the approved commit.
5. If this is the first release, restore the approved Contabo backup pair
   first (or require `WE_INITIAL_DATA_MODE=fresh` explicitly). Back up existing
   PostgreSQL on later releases, apply additive Alembic migrations, update typed
   `cms` views, and seed only missing approved static pages.
6. Start/recreate the API, admin, public and Caddy containers. Verify their
   health and update the `current` release symlink on success.
7. Caddy obtains/renews HTTPS certificates automatically once DNS resolves.

No cloning the separate Dashboard-WE repository, interactive SQL editing,
manually creating page tables or manually building containers is required.
No Contabo deployment workflow runs automatically in this branch.

## Admin workflow

`function/*/*_function.py` defines `ADMIN_FORM`, `DATABASE_TABLE`,
`PUBLIC_TEMPLATE`, and `PUBLIC_BINDINGS`. A change to that function file is
compiled into the container image, and the one-shot migration job updates
`public.modules` and typed read-only `cms.<table>` PostgreSQL views in one
transaction. Existing page data is retained. Added fields appear in the admin
after deployment, and their SQL view columns come directly from the manifest.

- **Modules**: repeatable Country/City/Category/Solution/Property modules.
- **Pages**: fixed Home/Enquiry/archives and Legal content.
- **Leads**: submissions in a dedicated PostgreSQL table.
- **Draft**: page values update, public HTML does not.
- **Preview**: render draft onto existing approved WE HTML.
- **Push to live**: freeze another immutable publication version and atomically
  place the real HTML into the private Nginx overlay volume.
- **Rollback**: reactivate a prior publication version, preserving its HTML.

The approved static pages are registered as page records on initial install,
with their existing published HTML as version 1. The publish engine never runs
the old generic renderer in production. A missing selector, unsafe URL or
unsupported repeater structure fails publication instead of silently changing
the design. Native assets and CSS continue to be served by the approved builder.

The `cms` PostgreSQL views expose field names as typed columns, but content
is stored once per page in `module_pages.values` JSON. Repeaters appear as
JSONB columns; `cms.pages`, `cms.all_pages`, and `cms.leads` provide familiar
left-pane groups in PostgreSQL tools. These views are **read-only**;
the authenticated admin handles updates and audit history.

## Backup, incident recovery, and privacy

- Daily twice-per-day cron tasks retain 7 days of short-term local PostgreSQL
  custom-format dumps with SHA-256 checksums.
- Configure a distinct off-server restic repository in the initial GitHub setup
  secret for encrypted daily/weekly backups. **Same-VPS-only backups are not
  disaster recovery**. Test a restore periodically.
- Docker volumes survive image replacement; the app rebuilds live HTML from
  the currently activated database snapshots at every restart.
- A failing migration or health gate aborts the release and retains backups
  and prior release directories rather than silently declaring success.
- Do not delete the old Contabo server or its exports until cutover and a
  successful restore drill are verified.
- PostgreSQL port 5432 and object-store port 9000 are never exposed on the
  VPS public interface.
- The .co.uk site keeps its existing `noindex` launch policy until explicitly
  approved to start indexing. This deployment does not change SEO policy.

## Operational commands (emergency only)

```bash
cd /opt/apps/WE/current
docker compose -f compose.hostinger.yaml ps
docker compose -f compose.hostinger.yaml logs -f --tail=100 api
bash ops/hostinger/backup.sh manual-check
```

## Scope and cutover boundary

**This repository deploys only Workspace by Emlen (WE).** The Accom/Skill
Salazar public website and student dashboard, Gym CRM, SaS and shared ingress
from Contabo remain independent applications. They require separate approved
releases, source database/media exports, domain verification and recovery
drills; they are **not** migrated by PR #122.

1Panel's OpenResty commonly binds ports 80/443. This repository uses Caddy
on those ports and refuses a first deployment if another proxy owns them.
Keep 1Panel for Docker/application management without installing a competing
OpenResty web server, or deliberately choose a single shared reverse proxy.
Do not automatically stop 1Panel, other apps or existing websites.

The first source backup must be created during a planned write freeze; this
pipeline copies only an approved existing archive (read-only) and never
silently freezes Contabo, selects a stale backup or edits production DNS.
Without source credentials and a validated archive, first deployment
**fails closed** before any app is published.

One-time Hostinger verification should include public website layout at
desktop/mobile widths, real lead delivery, admin login, and the published
Home/Enquiry and one Solution/Property before changing DNS.
