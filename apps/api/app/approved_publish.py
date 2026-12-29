"""Approved WE HTML publishing (not the generic CMS renderer).

The original static site is the immutable visual baseline. Publish makes a
snapshot by applying typed content to declared selectors, preserving its CSS,
scripts, classes and sections. Only authenticated, reviewed publications write
to the private Nginx overlay volume; drafts never appear in public.
"""
import copy
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(os.getenv("WE_APPROVED_ROOT", "/app/site-approved"))
LIVE = Path(os.getenv("WE_LIVE_ROOT", "/data/we-live"))
SEGMENT = re.compile(r"^[a-z0-9][a-z0-9-]{0,100}$")
IGNORED_TEXT_PARENTS = {"script", "style", "svg", "noscript"}
STATIC_ROUTES = {"home": "/", "enquiry": "/enquiry/",
                 "property_archive": "/workspaces/",
                 "solution_archive": "/solutions/", "locations_index": "/locations/"}


class PublicationError(ValueError):
    pass


def public_route(module: str, slug: str, explicit: str = "") -> str:
    """Canonical URL path with no query, encoded slash or path traversal."""
    if explicit:
        path = explicit
    elif module in STATIC_ROUTES:
        path = STATIC_ROUTES[module]
    elif module == "solution":
        path = "/managed-office/" + slug + "/"
    elif module == "category":
        path = "/managed-office/" + slug + "/"
    elif module == "properties":
        path = "/properties/" + slug + "/"
    elif module in ("country", "city"):
        path = "/locations/" + slug + "/"
    elif module == "legal":
        path = "/legal/" + slug + "/"
    else:
        path = "/" + module + "/" + slug + "/"
    if not isinstance(path, str) or not path.startswith("/") or not path.endswith("/"):
        raise PublicationError("Public URL must start and end with /")
    if any(c in path for c in ("\\", "%", "?", "#", "//")):
        raise PublicationError("Unsafe public URL")
    parts = [p for p in path.split("/") if p]
    if len(parts) > 5 or any(not SEGMENT.fullmatch(p) for p in parts):
        raise PublicationError("Unsafe public URL segment")
    if parts and parts[0] in ("api", "assets", "_cms_live", "admin", ".well-known"):
        raise PublicationError("Reserved public URL")
    if module in STATIC_ROUTES and path != STATIC_ROUTES[module]:
        raise PublicationError("The public URL for this static page is fixed")
    return path


def path_for_route(route: str) -> Path:
    clean = public_route("_route", "page", route)
    return Path(*[p for p in clean.strip("/").split("/") if p], "index.html")


def _approved_html(spec: dict, route: str) -> str:
    specific = ROOT / path_for_route(route)
    base = ROOT / path_for_route(spec.get("public_template") or "")
    chosen = specific if specific.is_file() else base
    root = ROOT.resolve()
    if not chosen.is_file() or not chosen.resolve().is_relative_to(root):
        raise PublicationError("Approved site HTML unavailable for " + route)
    if chosen.stat().st_size > 2_000_000:
        raise PublicationError("Approved page exceeds 2 MB")
    return chosen.read_text(encoding="utf-8")


def _visible_text_nodes(tag: Tag):
    return [n for n in tag.descendants if isinstance(n, NavigableString)
            and n.strip() and n.parent.name not in IGNORED_TEXT_PARENTS
            and not n.find_parent(attrs={"aria-hidden": "true"})]


def _set_text(tag: Tag, value: str):
    """Preserve existing markup, decorative SVGs, icons, CTA attributes."""
    if len(value) > 10000:
        raise PublicationError("Text field too long")
    if tag.get_text(" ", strip=True) == " ".join(value.split()):
        return
    nodes = _visible_text_nodes(tag)
    if nodes:
        nodes[0].replace_with(value)
        for node in nodes[1:]:
            node.replace_with("")
    else:
        tag.append(value)


def _safe_asset(value: str, *, iframe=False) -> bool:
    if not isinstance(value, str) or len(value) > 2048:
        return False
    if iframe:
        return value.startswith("https://www.google.com/maps/embed") or value.startswith("https://maps.google.com/maps")
    if value.startswith("/") and not value.startswith("//"):
        return not any(p in (".", "..") for p in value.split("/")) and not any(c in value for c in ("\\", "%"))
    parts = urlsplit(value)
    return parts.scheme == "https" and bool(parts.netloc) and not parts.username and not parts.password


def _set_image(tag: Tag, value: str):
    if not _safe_asset(value):
        raise PublicationError("Invalid image URL (HTTPS or same-origin path required)")
    img = tag if tag.name == "img" else tag.select_one("img")
    if not img:
        raise PublicationError("Image field has no image in approved template")
    img["src"] = value


def _repeater_item(item: Tag, value, index: int):
    if isinstance(value, str):
        text_target = item.select_one("h3,h4,summary,.title,.name,.hero-tag__label,p,span") or item
        _set_text(text_target, value)
    elif isinstance(value, dict):
        permitted = {"title", "name", "heading", "question", "description", "body",
                     "text", "answer", "href", "url", "image", "src", "alt"}
        if set(value) - permitted:
            raise PublicationError("Unsupported repeater keys: " + ", ".join(sorted(set(value) - permitted)))
        heading = next((value[k] for k in ("title", "name", "heading", "question") if k in value), None)
        desc = next((value[k] for k in ("description", "body", "text", "answer") if k in value), None)
        if heading is not None:
            target = item.select_one("h3,h4,summary,.title,.name,.hero-tag__label,.faq-toggle span") or item
            _set_text(target, str(heading))
        if desc is not None:
            target = item.select_one(".faq-answer,.we-policy-body,.sol-desc,.bn-row-copy,p")
            if target:
                _set_text(target, str(desc))
            else:
                raise PublicationError("Repeater item has no description target")
        url = value.get("href", value.get("url"))
        if url is not None:
            if not _safe_asset(str(url)):
                raise PublicationError("Unsafe repeater destination")
            link = item if item.name == "a" else item.select_one("a[href]")
            if not link:
                raise PublicationError("Repeater item has no link")
            link["href"] = str(url)
        imgurl = value.get("image", value.get("src"))
        if imgurl is not None:
            _set_image(item, str(imgurl))
        if value.get("alt") is not None:
            image = item if item.name == "img" else item.select_one("img")
            if image:
                image["alt"] = str(value["alt"])[:250]
    else:
        raise PublicationError("Repeater entries must be strings or objects")
    if item.has_attr("data-step"):
        item["data-step"] = str(index + 1)
    if item.has_attr("style") and "--i:" in item["style"]:
        item["style"] = re.sub(r"--i:\s*\d+", "--i:%d" % index, item["style"])
    # Avoid duplicated element IDs/aria-controls in cloned cards/accordions.
    for node in [item] + list(item.find_all(True)):
        if node.has_attr("id"):
            node["id"] = node["id"] + "-cms-" + str(index + 1)
        if node.has_attr("aria-controls"):
            node["aria-controls"] = node["aria-controls"] + "-cms-" + str(index + 1)


def _apply_repeater(soup: BeautifulSoup, selector: str, items: list):
    if len(items) > 40:
        raise PublicationError("Repeater exceeds 40 items")
    if not items:
        return
    originals = soup.select(selector)
    if not originals:
        raise PublicationError("No approved cards for repeater " + selector)
    # Unedited fields retain exact approved HTML, including carousels spread
    # over multiple parent wrappers. Only edited repeaters need a cloneable
    # single-parent structure.
    defaults = [_item_as_data(item) for item in originals]
    if items == defaults:
        return
    parent = originals[0].parent
    if any(node.parent is not parent for node in originals):
        raise PublicationError("Edited repeater cards must share one parent")
    template = copy.deepcopy(originals[0])
    for index, node in enumerate(originals):
        if index >= len(items):
            node.decompose()
        else:
            _repeater_item(node, items[index], index)
    last = originals[min(len(items),len(originals))-1] if originals else None
    for i in range(len(originals), len(items)):
        clone = copy.deepcopy(template)
        _repeater_item(clone, items[i], i)
        if last:
            last.insert_after(clone)
        else:
            parent.append(clone)
        last = clone


def _item_as_data(item: Tag):
    title = item.select_one("h3,h4,summary,.title,.name,.hero-tag__label")
    body = item.select_one(".faq-answer,.we-policy-body,.sol-desc,.bn-row-copy,p")
    if title or body:
        value = {}
        if title:
            value["title"] = title.get_text(" ", strip=True)
        if body:
            value["description"] = body.get_text(" ", strip=True)
        return value
    return item.get_text(" ", strip=True)


def extract_defaults(spec: dict, route: str) -> dict:
    soup = BeautifulSoup(_approved_html(spec, route), "html.parser")
    result = {}
    form = {f["name"]: f for f in spec.get("admin_form") or []}
    for field, binding in (spec.get("public_bindings") or {}).items():
        match = soup.select_one(binding["selector"])
        if not match or field not in form:
            continue
        ftype = form[field].get("type")
        if ftype == "repeater":
            result[field] = [_item_as_data(n) for n in soup.select(binding["selector"])]
        elif ftype == "image":
            img = match if match.name == "img" else match.select_one("img")
            if img and img.get("src"):
                result[field] = img["src"]
        elif match.name == "iframe":
            result[field] = match.get("src", "")
        else:
            result[field] = match.get_text(" ", strip=True)
    return result


def render_approved(spec: dict, route: str, values: dict, title: str) -> str:
    soup = BeautifulSoup(_approved_html(spec, route), "html.parser")
    form = {f["name"]: f for f in spec.get("admin_form") or []}
    bindings = spec.get("public_bindings") or {}
    for field, value in (values or {}).items():
        if value is None or value == "" or value == []:
            continue
        if field not in form:
            raise PublicationError("Unknown field in page " + field)
        binding = bindings.get(field)
        if not binding:
            raise PublicationError("Field not bound to approved template: " + field)
        selector = binding.get("selector")
        target = soup.select_one(selector) if selector else None
        if not target:
            raise PublicationError("Approved template does not contain " + field + " (" + str(selector) + ")")
        kind = form[field].get("type")
        if kind == "repeater":
            if not isinstance(value, list):
                raise PublicationError(field + " must be a JSON array")
            _apply_repeater(soup, selector, value)
        elif kind == "image":
            _set_image(target, str(value))
        elif target.name == "iframe":
            if not _safe_asset(str(value), iframe=True):
                raise PublicationError("Map embed URL must be from Google Maps")
            target["src"] = str(value)
        else:
            if not isinstance(value, (str, int, float)):
                raise PublicationError("Scalar expected for " + field)
            _set_text(target, str(value))
    if not soup.html or not soup.head or not soup.body:
        raise PublicationError("Approved HTML is not a complete page")
    canonical = soup.select_one('link[rel="canonical"]')
    url = os.environ.get("PUBLIC_SITE_URL", "https://workspacebyemlen.co.uk").rstrip("/") + route
    if canonical:
        canonical["href"] = url
    for meta in soup.select('meta[property="og:url"]'):
        meta["content"] = url
    if soup.title and title:
        soup.title.string = title + " | Workspace by Emlen"
    # Preserve the baseline's noindex policy and shared assets, not generic HTML.
    return str(soup)


def publish_file(route: str, html: str):
    dest = LIVE / path_for_route(route)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.parent.resolve().is_relative_to(LIVE.resolve()):
        raise PublicationError("Live path escapes deployment directory")
    fd, temp = tempfile.mkstemp(prefix=".we-publish-", suffix=".tmp", dir=dest.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(html)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, 0o644)
        os.replace(temp, dest)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def unpublish_file(route: str):
    path = LIVE / path_for_route(route)
    if path.is_file() and path.parent.resolve().is_relative_to(LIVE.resolve()):
        path.unlink()
