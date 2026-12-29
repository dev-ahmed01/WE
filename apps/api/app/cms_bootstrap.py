"""Idempotent fresh-install page inventory and publication reconciliation.

At every release, discover the approved static site's real URLs. Create any
missing CMS page rows without modifying edited pages. First-time snapshots are
the *actual compiled WE HTML*, not a redesign. Reconcile activated snapshots
onto the shared public webroot following restarts and deployment rollbacks.
"""
import json
import os
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .approved_publish import ROOT, LIVE, extract_defaults, path_for_route, publish_file, public_route
from .db import SessionLocal
from .models import ModulePage, ModulePublication

MANIFEST = Path(os.environ.get("WE_MANIFEST_PATH", "/app/function/modules.manifest.json"))


def _module_for_route(route: str):
    if route == "/":
        return "home"
    if route == "/enquiry/":
        return "enquiry"
    if route == "/workspaces/":
        return "property_archive"
    if route == "/solutions/":
        return "solution_archive"
    if route == "/locations/":
        return "locations_index"
    if route == "/coworking/" or route == "/managed-office/south-bangalore/":
        return "category"
    if route.startswith("/properties/"):
        return "properties"
    if route.startswith("/locations/") and route.count("/") == 3:
        segment = route.split("/")[2]
        return "country" if segment in ("india", "united-kingdom") else "city"
    if route.startswith("/legal/"):
        return "legal"
    if route.startswith(("/managed-office/", "/coworking/", "/meeting-rooms/")) or route == "/virtual-office/":
        return "solution"
    return None


def _route_slug(route: str, module: str):
    if module in ("home", "enquiry", "property_archive", "solution_archive", "locations_index"):
        return module
    return "-".join(route.strip("/").split("/")) or module


def seed_approved_catalogue(db: Session, manifest: dict):
    modules = {m["name"]: m for m in manifest["modules"]}
    count = 0
    # The website remains complete even if a static page has no CMS module yet.
    for file in sorted(ROOT.rglob("index.html")):
        if not file.is_file() or not file.resolve().is_relative_to(ROOT.resolve()):
            continue
        relative = file.relative_to(ROOT)
        route = "/" if len(relative.parts) == 1 else "/" + "/".join(relative.parts[:-1]) + "/"
        module = _module_for_route(route)
        if module not in modules:
            continue
        route = public_route(module, "", route)
        slug = _route_slug(route, module)
        existing = db.scalar(select(ModulePage).where(ModulePage.public_path == route))
        if not existing:
            existing = db.scalar(select(ModulePage).where(ModulePage.slug == slug))
        if existing:
            # Only complete the two *empty draft placeholders* created by the
            # manifest sync. All edited/imported pages are strictly preserved.
            if (existing.public_path is None and existing.active_publication_id is None
                    and not existing.values and existing.status == "draft"
                    and module in ("home", "enquiry") and existing.module_name == module):
                existing.public_path = route
                existing.values = extract_defaults(modules[module], route)
                pub = ModulePublication(module_name=module, page_id=existing.id,
                                        slug=existing.slug, version=1,
                                        html=file.read_text(encoding="utf-8"))
                db.add(pub)
                db.flush()
                existing.active_publication_id = pub.id
                existing.status = "published"
                count += 1
            elif existing.public_path is None and existing.module_name == module:
                existing.public_path = route
            continue
        spec = modules[module]
        title = "Home" if route == "/" else route.strip("/").split("/")[-1].replace("-", " ").title()
        values = extract_defaults(spec, route)
        page = ModulePage(module_name=module, title=title, slug=slug,
                          public_path=route, values=values, status="published")
        db.add(page)
        db.flush()
        original = file.read_text(encoding="utf-8")
        pub = ModulePublication(module_name=module, page_id=page.id, slug=slug,
                                version=1, html=original)
        db.add(pub)
        db.flush()
        page.active_publication_id = pub.id
        count += 1
    db.commit()
    return count


def recover_activation(db: Session):
    """Rebuild private overlay atomically from DB active snapshots.

    A failed container or missing Docker volume cannot silently lose a
    publication. Do not delete unpublished pages in the static baseline.
    """
    desired = set()
    pages = db.scalars(select(ModulePage).where(
        ModulePage.deleted_at.is_(None),
        ModulePage.active_publication_id.is_not(None),
        ModulePage.public_path.is_not(None))).all()
    for page in pages:
        pub = db.get(ModulePublication, page.active_publication_id)
        if not pub or pub.page_id != page.id or pub.module_name != page.module_name:
            raise RuntimeError("Invalid publication activation for page %s" % page.id)
        route = public_route(page.module_name, page.slug, page.public_path)
        destination = LIVE / path_for_route(route)
        desired.add(destination.resolve())
        if not destination.exists() or destination.read_text(encoding="utf-8") != pub.html:
            publish_file(route, pub.html)
    if LIVE.exists():
        for file in LIVE.rglob("index.html"):
            if file.resolve().is_relative_to(LIVE.resolve()) and file.resolve() not in desired:
                file.unlink()


def main():
    if not ROOT.is_dir():
        raise RuntimeError("Approved built website missing: " + str(ROOT))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        count = seed_approved_catalogue(db, manifest)
        print("Added %d approved WE site pages into CMS" % count, flush=True)


if __name__ == "__main__":
    main()
