"""WE CMS API: module definitions are generated from this repository's function files.

Run do-not-touch/tools/export_manifest.py during the build. Page values are stored
in module_pages; PostgreSQL named-column views are generated from the manifest.
Publishing must be connected to the approved public renderer before cutover.
"""
import json
import os
import re
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..deps import audit, fail
from ..models import ModulePage, ModulePublication, User, utcnow
from ..render import render_page_html
from ..approved_publish import (ROOT, PublicationError, public_route, path_for_route,
                                render_approved, publish_file, unpublish_file)
from ..security import admin, current_user
from ..legacy_editor import (build_schema, field_map, has_editable_snapshot, is_shared,
                             merge_values, supported_keys, valid_type)

router = APIRouter()
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

# WE main is the one source of module definitions. Dashboard-WE stores no
# authoritative definitions: every read pulls the manifest live from WE main
# (in-memory cached ~5 min). The WE repo is private, so it is read through the
# GitHub contents API with WE_REPO_TOKEN. The DB keeps only a last-known copy as
# an offline fallback, so the admin still works if WE main is momentarily down.
# The deployed WE image owns its generated manifest. No GitHub token, remote
# lookup or independently drifting CMS definition is required.
def _local_manifest_path():
    """Prefer the explicit container path; also support repository checkout tests."""
    configured = os.environ.get("WE_MANIFEST_PATH")
    if configured:
        return Path(configured)
    for root in Path(__file__).resolve().parents:
        candidate = root / "function" / "modules.manifest.json"
        if candidate.is_file():
            return candidate
    return Path("/app/function/modules.manifest.json")


def _fetch_we_manifest():
    path = _local_manifest_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("source") != "we/function" or not isinstance(data.get("modules"), list):
            return None
        return data
    except (OSError, ValueError, TypeError):
        return None


def _module_specs(db: Session = None) -> dict:
    """Module definitions, sourced ONLY from WE main. Returns {name: spec}.

    WE main (the function files, via modules.manifest.json) is the single source
    of truth. Dashboard-WE keeps no definition of its own -- there is no DB
    fallback copy. If WE main is briefly unreachable, the in-memory cache of the
    last successful fetch is served (still WE-main data); otherwise this is
    empty. The `db` arg is unused for definitions and kept only for call-site
    compatibility (page counts are queried separately)."""
    data = _fetch_we_manifest()
    mods = data.get("modules") if isinstance(data, dict) else None
    if isinstance(mods, list):
        return {m["name"]: m for m in mods if m.get("name")}
    return {}


def _spec_json(spec: dict, page_count: int = 0) -> dict:
    form = spec.get("admin_form") or []
    return {"name": spec["name"], "label": spec.get("label") or spec["name"],
            "singleton": bool(spec.get("singleton")),
            "table": spec.get("table") or "", "admin_form": form,
            "columns": spec.get("columns") or [], "sections": spec.get("sections") or [],
            "field_count": len(form), "page_count": page_count}


def _require_spec(db: Session, name: str) -> dict:
    spec = _module_specs(db).get(name)
    if not spec:
        fail(404, "Module not found")
    return spec


class PageInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    slug: str = Field('', max_length=255)
    public_path: str = Field('', max_length=400)
    values: dict = Field(default_factory=dict)
    status: str = Field('draft', pattern=r'^(draft|published)$')


class PagePatch(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    public_path: str | None = Field(None, max_length=400)
    values: dict | None = None
    status: str | None = Field(None, pattern=r'^(draft|published)$')


class LegacyEditInput(BaseModel):
    # Only the edited supported fields; merged into the stored values (never a
    # whole-object replacement). expected_updated_at guards against lost updates.
    values: dict = Field(default_factory=dict)
    expected_updated_at: str
    title: str | None = Field(None, min_length=1, max_length=200)
    seo: dict | None = None  # only written when the user explicitly edits SEO


def _slugify(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


LEGACY_LOCK_MESSAGE = (
    'This page is backed by preserved legacy CMS content and is locked against '
    'edits, deletion and republishing until a tested, lossless conversion is '
    'available. Its existing content and publication snapshots are unchanged.')


def _is_legacy_backed(p: ModulePage) -> bool:
    return getattr(p, 'legacy_page_id', None) is not None


def _guard_legacy(p: ModulePage) -> None:
    """Refuse destructive/mutating actions on legacy-backed pages (423 Locked)."""
    if _is_legacy_backed(p):
        fail(423, LEGACY_LOCK_MESSAGE)


def _archived_legacy_ids(db: Session) -> set:
    """IDs of legacy `pages` rows that are soft-deleted (deleted_at set). A module
    page whose legacy_page_id is in this set is backed by an archived legacy page
    -- its record is kept but it is not live on the public site.

    This does NOT fail open: if the archival lookup errors, we raise a controlled
    500 rather than returning an empty set, which would mislabel archived pages as
    active (and could expose a dead page as live)."""
    # Fresh Hostinger installations prune empty legacy tables. No old records
    # means there is no need to query a table that no longer exists.
    if not db.scalar(select(ModulePage.id).where(ModulePage.legacy_page_id.is_not(None)).limit(1)):
        return set()
    try:
        rows = db.execute(text('SELECT id FROM pages WHERE deleted_at IS NOT NULL')).scalars().all()
    except Exception:
        db.rollback()
        fail(500, 'Could not determine legacy archival status; refusing to list '
                  'pages to avoid presenting archived pages as active')
    return set(rows)


def _page_json(p: ModulePage, legacy_archived: bool = False) -> dict:
    return {'id': p.id, 'module': p.module_name, 'title': p.title, 'slug': p.slug,
            'public_path': p.public_path or public_route(p.module_name, p.slug),
            'active_publication_id': p.active_publication_id,
            'values': p.values or {},
            # An archived legacy page must not read as live/published in the admin.
            'status': 'archived' if legacy_archived else p.status,
            'raw_status': p.status,
            'updated_at': p.updated_at.isoformat(),
            'legacy_page_id': getattr(p, 'legacy_page_id', None),
            'seo': getattr(p, 'seo', None),
            'template_snapshot': getattr(p, 'template_snapshot', None),
            'legacy_locked': _is_legacy_backed(p),
            'legacy_archived': legacy_archived,
            # Editable through the legacy compatibility path: legacy-backed, not
            # archived, and has a usable template snapshot. Everything else stays
            # protected (read-only / 423).
            'legacy_editable': (_is_legacy_backed(p) and not legacy_archived
                                and has_editable_snapshot(getattr(p, 'template_snapshot', None)))}


def _public_path(module: str, slug: str) -> str:
    """Where this page's static file lives in WE's public/ folder. Nested folder +
    index.html gives the clean, extensionless URL (/category/coworking/) that the
    live site relies on for SEO -- see docs/architecture/SCHEMA.md."""
    return str(path_for_route(public_route(module, slug)))


def _latest_publication(db: Session, page_id: int):
    return db.scalar(select(ModulePublication)
                     .where(ModulePublication.page_id == page_id)
                     .order_by(ModulePublication.version.desc()))


def _publication_json(pub, include_html: bool = False, route: str | None = None) -> dict:
    if pub is None:
        return {'is_published': False, 'version': 0, 'public_path': None,
                'published_at': None, 'bytes': 0, 'html': None}
    out = {'is_published': True, 'version': pub.version,
           'public_path': str(path_for_route(route)) if route else _public_path(pub.module_name, pub.slug),
           'published_at': pub.published_at.isoformat(), 'bytes': len(pub.html or '')}
    out['html'] = pub.html if include_html else None
    return out


@router.post('/api/modules/sync')
def sync_modules(db: Session = Depends(get_db), user: User = Depends(admin)):
    """Re-read this deployment's function manifest; no GitHub cache or token."""
    # Function file changes reach the CMS only after a reviewed build/deploy.
    data = _fetch_we_manifest()
    mods = data.get('modules') if isinstance(data, dict) else None
    if not isinstance(mods, list):
        fail(502, 'Could not load local WE function manifest')
    audit(db, user, 'modules_sync', 'modules', {'count': len(mods), 'source': 'we-local-manifest'})
    db.commit()
    return {'synced': len(mods)}


def _active_counts(db: Session) -> dict:
    """Per-module count of ACTIVE pages -- archived legacy pages are excluded, so
    the sidebar/module counts stay consistent with the active listing."""
    archived = _archived_legacy_ids(db)
    rows = db.execute(select(ModulePage.module_name, ModulePage.legacy_page_id)
                      .where(ModulePage.deleted_at.is_(None))).all()
    counts: dict = {}
    for mod_name, lpid in rows:
        if lpid is not None and lpid in archived:
            continue
        counts[mod_name] = counts.get(mod_name, 0) + 1
    return counts


@router.get('/api/modules')
def list_modules(db: Session = Depends(get_db), _: User = Depends(current_user)):
    specs = _module_specs(db)  # live from WE main
    counts = _active_counts(db)
    return [_spec_json(s, counts.get(name, 0)) for name, s in sorted(specs.items())]


@router.get('/api/modules/{name}')
def get_module(name: str, db: Session = Depends(get_db), _: User = Depends(current_user)):
    spec = _require_spec(db, name)  # live from WE main
    return _spec_json(spec, _active_counts(db).get(name, 0))


@router.get('/api/modules/{name}/pages')
def list_module_pages(name: str, db: Session = Depends(get_db), _: User = Depends(current_user)):
    """Active pages only: module pages backed by an archived (soft-deleted) legacy
    page are excluded here and served by the /pages/archived view instead."""
    _require_spec(db, name)
    archived = _archived_legacy_ids(db)
    pages = db.scalars(
        select(ModulePage).where(ModulePage.module_name == name, ModulePage.deleted_at.is_(None))
        .order_by(ModulePage.updated_at.desc())).all()
    return [_page_json(p) for p in pages if getattr(p, 'legacy_page_id', None) not in archived]


@router.get('/api/modules/{name}/pages/archived')
def list_archived_module_pages(name: str, db: Session = Depends(get_db), _: User = Depends(current_user)):
    """Read-only view of module pages backed by an archived legacy page (the
    legacy row is soft-deleted). Their records and publication snapshots are
    preserved; they are never reactivated or republished (edits/publish/delete
    stay 423-locked)."""
    _require_spec(db, name)
    archived = _archived_legacy_ids(db)
    pages = db.scalars(
        select(ModulePage).where(ModulePage.module_name == name, ModulePage.deleted_at.is_(None))
        .order_by(ModulePage.updated_at.desc())).all()
    return [_page_json(p, legacy_archived=True)
            for p in pages if getattr(p, 'legacy_page_id', None) in archived]


def _validated_fields(spec: dict, values: dict):
    allowed = {f["name"]: f for f in spec.get("admin_form") or []}
    unknown = set(values) - set(allowed)
    if unknown:
        fail(422, "Unknown fields: " + ", ".join(sorted(unknown)))
    for key, value in values.items():
        ftype = allowed[key].get("type")
        if ftype == "repeater" and value is not None and not isinstance(value, list):
            fail(422, key + " requires a JSON array")
        if isinstance(value, list) and len(value) > 40:
            fail(422, key + " exceeds the maximum of 40 items")
        if ftype != "repeater" and isinstance(value, (list, dict)):
            fail(422, key + " requires a scalar value")


def _validated_route(db: Session, name: str, slug: str, path: str, page_id: int = 0):
    try:
        route = public_route(name, slug, path)
    except PublicationError as e:
        fail(422, str(e))
    existing = db.scalar(select(ModulePage.id).where(
        ModulePage.public_path == route, ModulePage.deleted_at.is_(None),
        ModulePage.id != page_id))
    if existing is not None:
        fail(409, "Public URL already belongs to another page")
    return route


@router.post('/api/modules/{name}/pages', status_code=201)
def create_module_page(name: str, payload: PageInput, db: Session = Depends(get_db),
                       user: User = Depends(admin)):
    spec = _require_spec(db, name)
    if spec.get('singleton') and db.scalar(select(ModulePage.id).where(
            ModulePage.module_name == name, ModulePage.deleted_at.is_(None))):
        fail(409, "This fixed page already exists")
    _validated_fields(spec, payload.values)
    slug = _slugify(payload.slug or payload.title)
    if not slug or not SLUG_RE.match(slug):
        fail(422, 'Invalid slug')
    if db.scalar(select(ModulePage.id).where(ModulePage.slug == slug, ModulePage.deleted_at.is_(None))):
        fail(409, "A page with this slug already exists")
    route = _validated_route(db, name, slug, payload.public_path)
    if get_settings().app_environment == 'production' and payload.status == 'published':
        fail(422, "Create draft first; use Push to live to publish")
    p = ModulePage(module_name=name, title=payload.title.strip(), slug=slug,
                   public_path=route, values=payload.values, status=payload.status)
    db.add(p)
    db.flush()
    audit(db, user, 'module_page_create', str(p.id), {'module': name, 'route': route})
    db.commit()
    db.refresh(p)
    return _page_json(p)


@router.get('/api/modules/{name}/pages/{page_id}')
def get_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                    _: User = Depends(current_user)):
    spec = _require_spec(db, name)
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    archived = (getattr(p, 'legacy_page_id', None) is not None
                and p.legacy_page_id in _archived_legacy_ids(db))
    # module -> page -> fields: the page's stored values + the module's form
    # definition + its DB columns + current publish state.
    return {'page': _page_json(p, legacy_archived=archived), 'fields': spec['admin_form'],
            'columns': spec.get('columns') or [],
            'publication': _publication_json(_active_publication(db, p), include_html=True, route=p.public_path)}


@router.patch('/api/modules/{name}/pages/{page_id}')
def update_module_page(name: str, page_id: int, payload: PagePatch, db: Session = Depends(get_db),
                       user: User = Depends(admin)):
    spec = _require_spec(db, name)
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    _guard_legacy(p)
    data = payload.model_dump(exclude_unset=True)
    if data.get('public_path') is not None:
        route = _validated_route(db, name, p.slug, data['public_path'] or '', page_id=p.id)
        if p.active_publication_id and route != p.public_path:
            fail(409, "Published pages cannot move URL; create a redirect/release migration")
        p.public_path = route
    if data.get('values') is not None:
        _validated_fields(spec, data['values'])
        p.values = data['values']
    if data.get('title') is not None:
        p.title = data['title'].strip()
    if data.get('status') is not None:
        if get_settings().app_environment == 'production' and data['status'] == 'published' and not p.active_publication_id:
            fail(422, 'Push to live is required to publish')
        p.status = data['status']
    p.updated_at = utcnow()
    audit(db, user, 'module_page_update', str(p.id), {'module': name})
    db.commit()
    db.refresh(p)
    return _page_json(p)


@router.delete('/api/modules/{name}/pages/{page_id}')
def delete_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                       user: User = Depends(admin)):
    _require_spec(db, name)
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    _guard_legacy(p)
    if p.active_publication_id:
        fail(409, 'Published pages cannot be deleted; protect their URL and publication history')
    p.deleted_at = utcnow()
    audit(db, user, 'module_page_delete', str(p.id), {'module': name})
    db.commit()
    return {'ok': True}


def _active_publication(db: Session, page: ModulePage):
    if page.active_publication_id:
        pub = db.get(ModulePublication, page.active_publication_id)
        if pub and pub.page_id == page.id:
            return pub
    # Legacy/dev compatibility: this does not activate or serve an orphan snapshot.
    return _latest_publication(db, page.id) if not os.environ.get("WE_APPROVED_ROOT") else None


def _render_approved_or_dev(spec: dict, page: ModulePage) -> str:
    if ROOT.is_dir() and os.environ.get("WE_APPROVED_ROOT"):
        return render_approved(spec, page.public_path or public_route(page.module_name, page.slug),
                               page.values or {}, page.title)
    if get_settings().app_environment == "production":
        raise PublicationError("Approved WE site templates not built in API image")
    return render_page_html(spec, page.title, page.slug, page.values or {})


@router.get('/api/modules/{name}/pages/{page_id}/preview', response_class=HTMLResponse)
def preview_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                        _: User = Depends(current_user)):
    spec = _require_spec(db, name)
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, "Page not found")
    _guard_legacy(p)
    try:
        html = _render_approved_or_dev(spec, p)
    except PublicationError as e:
        fail(422, str(e))
    return HTMLResponse(content=html, headers={"Cache-Control": "no-store",
                                               "X-Robots-Tag": "noindex, nofollow"})


@router.post('/api/modules/{name}/pages/{page_id}/publish')
def publish_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                        user: User = Depends(admin)):
    spec = _require_spec(db, name)
    p = db.scalar(select(ModulePage).where(ModulePage.id == page_id).with_for_update())
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, "Page not found")
    _guard_legacy(p)
    route = _validated_route(db, name, p.slug, p.public_path or '', page_id=p.id)
    _validated_fields(spec, p.values or {})
    try:
        html = _render_approved_or_dev(spec, p)
    except PublicationError as e:
        fail(422, str(e))
    old = _active_publication(db, p)
    version = (_latest_publication(db, p.id).version + 1) if _latest_publication(db, p.id) else 1
    pub = ModulePublication(module_name=name, page_id=p.id, slug=p.slug,
                            version=version, html=html)
    db.add(pub)
    db.flush()
    p.public_path = route
    p.active_publication_id = pub.id
    p.status = 'published'
    p.updated_at = utcnow()
    audit(db, user, 'module_page_publish', str(p.id),
          {'route': route, 'version': version, 'approved_template': True})
    use_live = ROOT.is_dir() and bool(os.environ.get("WE_APPROVED_ROOT"))
    try:
        if use_live:
            publish_file(route, html)
        db.commit()
    except Exception:
        db.rollback()
        if use_live:
            if old:
                publish_file(route, old.html)
            else:
                unpublish_file(route)
        raise
    db.refresh(pub)
    return {'page': _page_json(p), 'publication': _publication_json(pub, include_html=True, route=route)}


@router.post('/api/modules/{name}/pages/{page_id}/unpublish')
def unpublish_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                          user: User = Depends(admin)):
    """Take a CMS-only page offline without exposing a built-in static fallback.

    Version history and draft values remain intact. Fixed approved WE routes must
    stay published until a route-level tombstone/404 mechanism is implemented.
    """
    _require_spec(db, name)
    p = db.scalar(select(ModulePage).where(ModulePage.id == page_id).with_for_update())
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    _guard_legacy(p)
    old = _active_publication(db, p)
    if old is None:
        fail(409, 'Page is not published')
    route = _validated_route(db, name, p.slug, p.public_path or '', page_id=p.id)
    if (ROOT / path_for_route(route)).is_file():
        fail(409, 'This is a built-in website page. Unpublishing would expose the static page; use a replacement or approved route removal instead.')
    use_live = ROOT.is_dir() and bool(os.environ.get('WE_APPROVED_ROOT'))
    if not use_live:
        fail(503, 'Live publishing storage is unavailable')
    p.active_publication_id = None
    p.status = 'draft'
    p.updated_at = utcnow()
    audit(db, user, 'module_page_unpublish', str(p.id), {'route': route})
    try:
        unpublish_file(route)
        db.commit()
    except Exception:
        db.rollback()
        publish_file(route, old.html)
        raise
    return {'page': _page_json(p), 'publication': _publication_json(None)}


@router.post('/api/modules/{name}/pages/{page_id}/rollback/{version}')
def rollback_module_page(name: str, page_id: int, version: int,
                         db: Session = Depends(get_db), user: User = Depends(admin)):
    _require_spec(db, name)
    p = db.scalar(select(ModulePage).where(ModulePage.id == page_id).with_for_update())
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, "Page not found")
    _guard_legacy(p)
    target = db.scalar(select(ModulePublication).where(
        ModulePublication.page_id == page_id, ModulePublication.version == version))
    if not target:
        fail(404, "Publication version not found")
    old = _active_publication(db, p)
    route = _validated_route(db, name, p.slug, p.public_path or '', page_id=p.id)
    p.active_publication_id = target.id
    p.status = 'published'
    p.updated_at = utcnow()
    audit(db, user, 'module_page_rollback', str(p.id), {'to_version': version, 'route': route})
    use_live = ROOT.is_dir() and bool(os.environ.get("WE_APPROVED_ROOT"))
    try:
        if use_live:
            publish_file(route, target.html)
        db.commit()
    except Exception:
        db.rollback()
        if use_live:
            if old:
                publish_file(route, old.html)
            else:
                unpublish_file(route)
        raise
    return {'page': _page_json(p), 'publication': _publication_json(target, include_html=True, route=route)}


@router.get('/api/modules/{name}/pages/{page_id}/published', response_class=HTMLResponse)
def view_published_module_page(name: str, page_id: int, db: Session = Depends(get_db),
                               _: User = Depends(current_user)):
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, "Page not found")
    pub = _active_publication(db, p)
    if pub is None:
        fail(404, "Not published yet")
    return HTMLResponse(content=pub.html, headers={'Cache-Control':'no-store'})


@router.get('/api/modules/{name}/pages/{page_id}/legacy')
def legacy_metadata(name: str, page_id: int, db: Session = Depends(get_db),
                    user: User = Depends(admin)):
    """Expose the preserved legacy metadata backing this module page to admins
    (read-only). Reads the retained `pages` and `publications` tables; it never
    writes to or converts them. 404 unless the page is legacy-backed."""
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    if not _is_legacy_backed(p):
        fail(404, 'Not a legacy-backed page')
    archived = p.legacy_page_id in _archived_legacy_ids(db)
    row = db.execute(text(
        'SELECT id, title, slug, status, published_version, "values", seo, template_snapshot '
        'FROM pages WHERE id = :id'), {'id': p.legacy_page_id}).mappings().first()
    pubs = db.execute(text(
        'SELECT version, slug, published_at FROM publications '
        'WHERE page_id = :id ORDER BY version DESC'), {'id': p.legacy_page_id}).mappings().all()
    return {
        'module_page': _page_json(p, legacy_archived=archived),
        'legacy_page': dict(row) if row else None,
        'legacy_archived': archived,
        # These are stored render snapshots -- their existence does NOT verify the
        # page is live on the public website.
        'publications': [dict(x) for x in pubs],
        'publications_are_snapshots': True,
        'locked': True,
        'note': LEGACY_LOCK_MESSAGE,
    }


# ----------------------------------------------------------------- legacy editor

@router.get('/api/modules/{name}/pages/{page_id}/legacy-editor')
def legacy_editor(name: str, page_id: int, db: Session = Depends(get_db),
                  user: User = Depends(admin)):
    """The legacy-compatible editor schema for a legacy-backed page: editable
    sections/fields built from its preserved template_snapshot, the saved values
    (exact types), template defaults (display-only), and any unknown stored keys
    (preserved, read-only). Archived or snapshot-less pages are returned
    read-only (editable=false) and are never mutated here."""
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    archived = (getattr(p, 'legacy_page_id', None) is not None
                and p.legacy_page_id in _archived_legacy_ids(db))
    snapshot = getattr(p, 'template_snapshot', None)
    editable = _is_legacy_backed(p) and not archived and has_editable_snapshot(snapshot)
    return {
        'page': _page_json(p, legacy_archived=archived),
        'schema': build_schema(snapshot, p.values or {}),
        'editable': editable,
        'archived': archived,
        'concurrency_token': p.updated_at.isoformat(),
        'seo': getattr(p, 'seo', None),
        'publication': _publication_json(_latest_publication(db, p.id)),
        'note': None if editable else LEGACY_LOCK_MESSAGE,
    }


@router.patch('/api/modules/{name}/pages/{page_id}/legacy')
def save_legacy_page(name: str, page_id: int, payload: LegacyEditInput,
                     db: Session = Depends(get_db), user: User = Depends(admin)):
    """Transactional, concurrency-safe partial edit of an eligible legacy page.

    Merges only the edited supported fields into the stored values -- unrelated
    keys keep their exact JSON types/values; template_snapshot is never touched;
    SEO changes only when explicitly provided. Archived or unsupported pages stay
    423-locked, so legacy content and publication snapshots can never be lost or
    overwritten here."""
    # Acquire a row-level lock FIRST (SELECT ... FOR UPDATE on Postgres) so the
    # check-then-write below is atomic: a concurrent editor blocks here until we
    # commit, then sees our updated_at and is rejected with 409. On engines
    # without row locks (SQLite) writes are already serialized.
    locked = db.execute(
        select(ModulePage).where(ModulePage.id == page_id).with_for_update()
    ).scalar_one_or_none()
    p = locked
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    if getattr(p, 'legacy_page_id', None) is not None and p.legacy_page_id in _archived_legacy_ids(db):
        fail(423, LEGACY_LOCK_MESSAGE)
    snapshot = getattr(p, 'template_snapshot', None)
    if not (_is_legacy_backed(p) and has_editable_snapshot(snapshot)):
        fail(423, LEGACY_LOCK_MESSAGE)
    # Optimistic concurrency, re-checked UNDER the lock (not before it).
    if payload.expected_updated_at != p.updated_at.isoformat():
        fail(409, 'This page was modified since you opened it; reload and reapply your changes.')
    allowed = supported_keys(snapshot)          # page-mode, non-shared, supported kinds only
    fmap = field_map(snapshot)
    # Reject edits to fields that aren't writable per-page (unknown, unsupported,
    # static/global/shared) and values whose JSON type doesn't match the field.
    for key, value in (payload.values or {}).items():
        f = fmap.get(key)
        if key not in allowed:
            if f is not None and is_shared(f):
                fail(422, 'Field %s is shared/static content and cannot be edited from a single page' % key)
            fail(422, 'Field %s is not an editable field on this page' % key)
        kind = (f.get('kind') or f.get('type') or 'text')
        if not valid_type(kind, value):
            fail(422, 'Field %s expects a %s value' % (key, kind))
    try:
        merged = merge_values(p.values or {}, payload.values, allowed)
    except KeyError as exc:
        fail(422, 'Field %s is not an editable field on this page' % exc.args[0])
    changed = sorted(payload.values.keys())
    p.values = merged
    if payload.title is not None:
        p.title = payload.title.strip()
    if payload.seo is not None:                    # only on explicit SEO edit
        p.seo = payload.seo
    p.updated_at = utcnow()
    audit(db, user, 'legacy_page_edit', str(p.id),
          {'module': name, 'fields': changed, 'seo_edited': payload.seo is not None})
    db.commit()
    db.refresh(p)
    return {
        'page': _page_json(p),
        'schema': build_schema(getattr(p, 'template_snapshot', None), p.values or {}),
        'concurrency_token': p.updated_at.isoformat(),
    }


@router.get('/api/modules/{name}/pages/{page_id}/legacy-preview')
def legacy_preview(name: str, page_id: int, db: Session = Depends(get_db),
                   user: User = Depends(admin)):
    """Authenticated DRAFT preview rendered from the page's ORIGINAL template
    HTML (object storage). Read-only: it changes no public content and never
    publishes. Fails safe -- if the template or object storage is unavailable it
    returns available=false with a reason and no HTML, rather than a generic
    layout. Not available for archived pages."""
    from ..legacy_render import fetch_template_html, render_preview, safe_object_key
    p = db.get(ModulePage, page_id)
    if not p or p.module_name != name or p.deleted_at is not None:
        fail(404, 'Page not found')
    snapshot = getattr(p, 'template_snapshot', None)
    if not (_is_legacy_backed(p) and has_editable_snapshot(snapshot)):
        return {'available': False, 'reason': 'not_a_legacy_template_page', 'html': None, 'warnings': []}
    archived = (getattr(p, 'legacy_page_id', None) is not None
                and p.legacy_page_id in _archived_legacy_ids(db))
    object_key = snapshot.get('object_key') if isinstance(snapshot, dict) else None
    if not safe_object_key(object_key):
        return {'available': False, 'reason': 'no_safe_template_object_key', 'html': None,
                'warnings': [], 'object_key': object_key, 'archived': archived}
    template_html = fetch_template_html(object_key)
    if template_html is None:
        return {'available': False, 'reason': 'template_html_unavailable', 'html': None,
                'warnings': [], 'object_key': object_key, 'archived': archived}
    # Match the original CMS render contract: global fields are resolved from
    # the retained shared_content table, not from a page's saved values.
    try:
        global_values = dict(db.execute(
            text('SELECT key, value FROM shared_content')
        ).all())
    except Exception:
        db.rollback()
        return {'available': False, 'reason': 'shared_content_unavailable',
                'html': None, 'warnings': ['shared_content_unavailable'],
                'object_key': object_key, 'archived': archived}
    html, report = render_preview(template_html, snapshot, p.values or {},
                                  shared=global_values)
    coverage = report.get('coverage', {})
    if html is None:
        return {'available': False, 'reason': 'render_failed', 'html': None,
                'warnings': report.get('warnings', []), 'coverage': coverage,
                'object_key': object_key, 'archived': archived}
    return {'available': True, 'html': html, 'warnings': report.get('warnings', []),
            'coverage': coverage, 'object_key': object_key, 'archived': archived,
            # parity != availability: a rendered preview whose saved values were
            # not all placed is explicitly NOT verified.
            'note': 'Compatibility draft preview from the original template. '
                    'parity=%s. Not verified against the live site and not a publish.'
                    % coverage.get('parity', 'unknown')}
