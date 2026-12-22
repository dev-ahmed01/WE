#!/usr/bin/env python3
"""
Compose the Workspace by Emlen static site from page masters and shared components.

  python3 tools/build.py            -> reads ./source, writes ./public

What it does (all reproducible, nothing hand-edited in the output):
  * pulls every base64 image / PDF out of HTML, CSS and JS into /assets (deduplicated by content hash)
  * pulls all <style> and <script> blocks into fingerprinted files (immutable-cache friendly)
  * shares one copy of GSAP / ScrollTrigger between pages
  * rewrites <head> (title, description, canonical, robots, Open Graph, icons, fonts, JSON-LD)
  * wires the four pages together (nav, brand -> home, footers, office tiles)
  * replaces the three different form handlers with one (API endpoint if configured, WhatsApp otherwise)
  * generates 404.html, robots.txt, sitemap.xml, manifest, favicons, OG image
Every string patch is asserted to match exactly once, so the build fails loudly if a source page changes.
"""
import base64, hashlib, html, io, json, os, re, shutil, sys, datetime
from pathlib import Path
from PIL import Image, ImageDraw

from .paths import ROOT, SRC
OUT = Path(os.environ.get("EMLEN_OUT", ROOT / "public"))
SITE_URL = os.environ.get("EMLEN_SITE_URL", "https://workspacebyemlen.co.in")
TODAY = datetime.date.today().isoformat()
PHONE_TEL = "+919814953954"
PHONE_PRETTY = "+91 98149 53954"
BRAND_RED = "#ED2024"
# The .co.uk preview is not intended for crawler visits. Deny crawling through
# robots.txt and retain noindex/nofollow metadata if the pages are accessed.
ROBOTS_POLICY = "noindex, nofollow, noarchive, nosnippet, noimageindex"
SOLUTION_GROUPS = json.loads((SRC / "data/solutions.json").read_text(encoding="utf-8"))
CATALOGUE_GROUPS = json.loads((SRC / "data/navigation.json").read_text(encoding="utf-8"))['catalogue_groups']
HOME_SOLUTION_GROUPS = json.loads((SRC / "data/navigation.json").read_text(encoding="utf-8"))['home_solution_groups']
# The nav mega-menu lists every workspace category (so admin-pushed pages in any
# of them have somewhere to appear), independently of which ones the homepage
# tile matrix (home_photo_solutions, below) currently shows.
NAV_CATEGORY_GROUPS = json.loads((SRC / "data/navigation.json").read_text(encoding="utf-8"))['nav_category_groups']

DIRECTORY_CATEGORIES = json.loads((SRC / "data/navigation.json").read_text(encoding="utf-8"))['directory_categories']

def directory_solution_options():
    # Expose every supported category while retaining verified property inventory.
    return '<option value="">All solutions</option>'+''.join('<option value="'+key+'">'+html.escape(name)+'</option>' for key, name in DIRECTORY_CATEGORIES)

def navigation_solution_groups():
    """Mega-menu category list: all six workspace categories, each a container
    the client-side CMS feed (navigation.js) can inject admin-pushed pages
    into, even before any page exists in that category."""
    products = {p["name"]: p for group in SOLUTION_GROUPS for p in group["products"]}
    groups = []
    for group_id, title, entries in NAV_CATEGORY_GROUPS:
        links = []
        for entry in entries:
            name, product = entry[:2]
            if product not in products:
                raise ValueError(f"Navigation sub-solution {name!r} has no real destination: {product!r}")
            # Alias names such as Conference Rooms and Business Address share
            # the canonical Meeting Rooms / Virtual Office detail page. They
            # must never silently link to a generic enquiry anchor.
            links.append({"name": name, "href": products[product]["href"]})
        groups.append({"id": group_id, "title": title, "products": links})
    return groups

NAV_SCRIPT = (ROOT / "packages/static/navigation/navigation.js").read_text(encoding="utf-8").replace("/* SOLUTION_CATALOGUE */ []", json.dumps(navigation_solution_groups(), ensure_ascii=False))
NAV_STYLE = (ROOT / "packages/static/navigation/navigation.css").read_text(encoding="utf-8")

PAGES = json.loads((SRC / "data/pages.json").read_text(encoding="utf-8"))
# Pages built from a byte-for-byte duplicate of One-Person Office's bespoke
# master.html (same structure, CSS classes, JS behaviour and CTAs), differing
# only in the page-specific text/images substituted into it at source. Every
# generic one-person-only hook below must also run for these pages.
ONE_PERSON_STYLE_KEYS = ("one-person", "private-office", "small-team-office", "large-team-office", "full-floor-office")

def duplicated_page_solution_param(url):
    """Mirrors solution.py's _enquiry_href: the enquiry route's solution
    param depends on which family a duplicated page belongs to, not just
    its page key."""
    if url.startswith("/virtual-office/"):
        return "virtual-office"
    if url.startswith("/coworking/"):
        return "coworking"
    if url.startswith("/meeting-rooms/"):
        return "meeting"
    return "managed-office"
HOME_DESCRIPTION = ("Flexible, fully managed workspaces in South Bengaluru: private offices, coworking and team "
                    "offices in Jayanagar, JP Nagar, Bannerghatta Road and Arekere.")

# ----------------------------------------------------------------------------------------------- helpers
def rep(text, old, new, count=1, label=""):
    n = text.count(old)
    if n != count:
        raise SystemExit(f"PATCH FAILED ({label or old[:60]!r}): expected {count} match(es), found {n}")
    return text.replace(old, new)

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:10]

def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", html.unescape(s).lower()).strip("-")
    return s[:48] or "image"

def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    path.write_bytes(data)

# ----------------------------------------------------------------------------------------------- assets
IMG_NAMES = {}   # hash -> public path
EXT = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif",
       "image/svg+xml": "svg", "application/pdf": "pdf"}
DATA_RE = re.compile(r"data:([a-z]+/[a-z0-9.+-]+);base64,([A-Za-z0-9+/=]{300,})")

def label_for(text, m):
    """Best human label for a data URI from its surrounding markup (alt text / JS tuple label)."""
    before = text[max(0, m.start() - 400):m.start()]
    after = text[m.end():m.end() + 400]
    tag = re.search(r"<img[^>]*$", before)
    if tag:
        a = re.search(r'alt="([^"]+)"', before[tag.start():] + after.split(">")[0])
        if a:
            return a.group(1)
    j = re.match(r"['\"],\s*['\"]([^'\"]{3,40})['\"]", after)
    if j:
        return j.group(1)
    n = re.search(r"name:\s*'([^']+)',\s*img:\s*['\"]$", before)
    if n:
        return n.group(1)
    if "application/pdf" in m.group(1):
        return "office-decision-checklist"
    return ""

def extract_data_uris(text):
    def sub(m):
        mime, b64 = m.group(1), m.group(2)
        raw = base64.b64decode(b64)
        h = sha(raw)
        if h not in IMG_NAMES:
            ext = EXT.get(mime, "bin")
            folder = "files" if ext == "pdf" else "img"
            name = f"{slug(label_for(text, m)) if label_for(text, m) else 'img'}-{h[:8]}.{ext}"
            IMG_NAMES[h] = f"/assets/{folder}/{name}"
            write(IMG_NAMES[h].lstrip("/"), raw)
        return IMG_NAMES[h]
    return DATA_RE.sub(sub, text)

def normalize_brand_red(text):
    """Normalize legacy brand aliases, retaining original alpha values."""
    text = re.sub(r'(#|%23)(?:df2024|ed2024)\b', lambda m: m.group(1) + BRAND_RED[1:], text, flags=re.I)
    return re.sub(r'\b223\s*,\s*32\s*,\s*36\b', '237,32,36', text)

def asset(kind, stem, content):
    """Write a fingerprinted css/js asset, return its public path."""
    content = normalize_brand_red(content)
    name = f"{stem}.{sha(content)}.{kind}"
    folder = "css" if kind == "css" else "js"
    path = f"/assets/{folder}/{name}"
    write(path.lstrip("/"), content)
    if kind == "js":
        # CMS-rendered master pages need stable names across future WE builds.
        # Never use immutable caching for these aliases (see nginx.conf).
        write(f"assets/js/current/{stem}.js", content)
    return path

# ----------------------------------------------------------------------------------------------- html parsing
STYLE_RE = re.compile(r"<style([^>]*)>(.*?)</style>", re.S)
SCRIPT_RE = re.compile(r"<script([^>]*)>(.*?)</script>", re.S)
FONT_RE = re.compile(r"https://fonts\.googleapis\.com/css2\?[^\"')\s]+")

def split_head_body(text):
    m = re.search(r"<body[^>]*>", text)
    return text[:m.start()], m.group(0), text[m.end():].replace("</body>", "").replace("</html>", "").rstrip() + "\n"

def collect_meta(head):
    metas = {}
    for m in re.finditer(r"<meta\b([^>]*?)/?>", head):
        attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', m.group(1)))
        key = attrs.get("name") or attrs.get("property")
        if key and "content" in attrs:
            metas[key] = html.unescape(attrs["content"])
    return metas

def build_css(head, key):
    parts, font_url = [], None
    for m in STYLE_RE.finditer(head):
        css = m.group(2)
        sid = re.search(r'id="([^"]+)"', m.group(1))
        imp = re.search(r"@import\s+url\((['\"]?)(https://fonts\.googleapis\.com[^)'\"]+)\1\)\s*;?", css)
        if imp:
            font_url = html.unescape(imp.group(2))
            css = css.replace(imp.group(0), "")
        parts.append(f"/* ---- {sid.group(1) if sid else 'base'} ---- */\n{css.strip()}\n")
    css = "\n".join(parts)
    return css, font_url

def extract_scripts(body, key):
    """Replace every <script> in the body with deferred external references; returns new body."""
    pos, out, n = 0, [], 0
    pending = []        # consecutive inline scripts get merged into one file

    def flush():
        nonlocal n
        if pending:
            n += 1
            out.append(f'<script src="{asset("js", f"{key}-{n}", chr(10).join(pending))}" defer></script>')
            pending.clear()

    for m in SCRIPT_RE.finditer(body):
        between = body[pos:m.start()]
        attrs, code = m.group(1), m.group(2)
        if between.strip():
            flush()
        out.append(between if between.strip() else "")
        pos = m.end()
        if "src=" in attrs:
            raise SystemExit("unexpected external script in source")
        if "ld+json" in attrs:
            flush(); out.append(m.group(0)); continue
        vendor = re.match(r"\s*/\*!\s*\n\s*\*\s*(GSAP|ScrollTrigger)\s+([\d.]+)", code)
        if vendor:
            flush()
            out.append(f'<script src="{asset("js", f"vendor/{vendor.group(1).lower()}-{vendor.group(2)}", code)}" defer></script>')
            continue
        # The lead dialog must initialise even if an unrelated legacy
        # animation script throws. Give it an independent deferred asset.
        if any(marker in code for marker in ("/* we-independent-consultation */",
                                             "/* we-independent-property-drawer */",
                                             "/* we-independent-location-directory */")):
            flush()
            suffix = ("property-drawer" if "/* we-independent-property-drawer */" in code else
                      "location-directory" if "/* we-independent-location-directory */" in code else
                      "consultation")
            out.append(f'<script src="{asset("js", f"{key}-{suffix}", code.strip())}" defer></script>')
            continue
        pending.append(code.strip() + ";")
    flush()
    out.append(body[pos:])
    return "".join(out)

# ----------------------------------------------------------------------------------------------- head
def make_head(page, metas, css_path, font_url, title, extra_css=()):
    url = SITE_URL + page["url"]
    desc = metas.get("description") or HOME_DESCRIPTION
    og_title = metas.get("og:title") or title
    og_desc = metas.get("og:description") or desc
    parts = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f"<title>{html.escape(title)}</title>",
        f'<meta name="description" content="{html.escape(desc, quote=True)}">',
        f'<meta name="robots" content="{ROBOTS_POLICY}">',
        f'<link rel="canonical" href="{url}">',
        f'<meta name="theme-color" content="{metas.get("theme-color", "#ffffff")}">',
        '<meta name="format-detection" content="telephone=no">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Workspace by Emlen">',
        '<meta property="og:locale" content="en_IN">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:title" content="{html.escape(og_title, quote=True)}">',
        f'<meta property="og:description" content="{html.escape(og_desc, quote=True)}">',
        f'<meta property="og:image" content="{SITE_URL}/assets/img/og-image.jpg">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="/favicon.ico" sizes="32x32">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
    ]
    if font_url:
        parts.append(f'<link rel="stylesheet" href="{html.escape(font_url, quote=True)}">')
    parts.append(f'<link rel="stylesheet" href="{css_path}">')
    parts.append('<link rel="stylesheet" href="/assets/css/site.css">')
    footer_css = (ROOT / "packages/static/footer/footer.css").read_text(encoding="utf-8") + (ROOT / "packages/static/footer/icons.css").read_text(encoding="utf-8")
    parts.append('<link rel="stylesheet" href="'+asset("css", "site-footer", footer_css)+'">')
    parts.append('<link rel="stylesheet" href="'+asset("css","matched-card-corners",(ROOT / "packages/static/cards/matched-card-corners.css").read_text(encoding="utf-8"))+'">')
    parts.append(f'<link rel="stylesheet" href="/assets/css/site-navigation.{sha(normalize_brand_red(NAV_STYLE))}.css">')
    parts.append('<script src="/assets/js/config.js"></script>')
    parts.append('<script src="/assets/js/site.js" defer></script>')
    parts.append('<script src="'+asset("js", "we-cms-live", (SRC / "runtime/live-publication.js").read_text(encoding="utf-8"))+'" defer></script>')
    parts.append('<script src="'+asset("js", "we-cms-shared-modules", (SRC / "runtime/live-shared-modules.js").read_text(encoding="utf-8"))+'" defer></script>')
    parts.append(f'<script src="/assets/js/site-navigation.{sha(normalize_brand_red(NAV_SCRIPT))}.js" defer></script>')
    return "\n".join(parts)

def json_ld(page):
    crumbs = {"home": [("Home", "/")],
              "workspaces": [("Home", "/"), ("Workspaces", "/workspaces/")],
              "legal": [("Home", "/"), ("Legal", "/legal/")],
              "category": [("Home", "/"), ("Managed offices in South Bangalore", page["url"])],
              "one-person": [("Home", "/"), ("Managed offices in South Bangalore",
                                             "/managed-office/south-bangalore/"),
                             ("One Person Office", page["url"])],
              "private-office": [("Home", "/"), ("Managed offices in South Bangalore",
                                             "/managed-office/south-bangalore/"),
                             ("Private Offices", page["url"])],
              "small-team-office": [("Home", "/"), ("Managed offices in South Bangalore",
                                             "/managed-office/south-bangalore/"),
                             ("Small Team Office", page["url"])],
              "large-team-office": [("Home", "/"), ("Managed offices in South Bangalore",
                                             "/managed-office/south-bangalore/"),
                             ("Large Team Office", page["url"])],
              "full-floor-office": [("Home", "/"), ("Managed offices in South Bangalore",
                                             "/managed-office/south-bangalore/"),
                             ("Full Floor Office", page["url"])]}[page["key"]]
    graph = []
    if page["key"] == "home":
        graph.append({
            "@type": "Organization", "@id": SITE_URL + "/#org", "name": "Workspace by Emlen", "url": SITE_URL + "/",
            "logo": SITE_URL + "/assets/img/og-image.jpg", "telephone": PHONE_TEL,
            "areaServed": ["Jayanagar", "JP Nagar", "Bannerghatta Road", "Arekere", "Bengaluru"],
            "contactPoint": {"@type": "ContactPoint", "telephone": PHONE_TEL, "contactType": "sales",
                             "areaServed": "IN", "availableLanguage": ["en"]}})
    if len(crumbs) > 1:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + u}
            for i, (n, u) in enumerate(crumbs)]})
    if not graph:
        return ""
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph},
                                                             ensure_ascii=False) + "</script>"

# ----------------------------------------------------------------------------------------------- shared files
CONFIG_JS = (SRC / "runtime/config.js").read_text(encoding="utf-8")

SITE_JS = (SRC / "runtime/site.js").read_text(encoding="utf-8")

SITE_CSS = (SRC / "runtime/site.css").read_text(encoding="utf-8")

NOT_FOUND = (SRC / "pages/error/404.html").read_text(encoding="utf-8")

# ----------------------------------------------------------------------------------------------- icons / og
def _font(size):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def make_icons():
    """Placeholder monogram (white 'w' on brand red). Swap favicon.svg / favicon.ico / icons for the real mark."""
    size = 512
    tile = Image.new("RGB", (size, size), BRAND_RED)
    d = ImageDraw.Draw(tile)
    f = _font(400)
    l, t, r, b = d.textbbox((0, 0), "w", font=f)
    d.text(((size - (r - l)) / 2 - l, (size - (b - t)) / 2 - t - 6), "w", font=f, fill="white")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=112, fill=255)
    rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0)); rounded.paste(tile, (0, 0), mask)
    write("apple-touch-icon.png", _png(tile.resize((180, 180), Image.LANCZOS)))
    write("assets/icons/icon-192.png", _png(tile.resize((192, 192), Image.LANCZOS)))
    write("assets/icons/icon-512.png", _png(tile))
    buf = io.BytesIO(); rounded.resize((48, 48), Image.LANCZOS).save(buf, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    write("favicon.ico", buf.getvalue())
    b64 = base64.b64encode(_png(rounded.resize((128, 128), Image.LANCZOS))).decode()
    write("favicon.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><image href="data:image/png;base64,{b64}" width="128" height="128"/></svg>')

def _png(im):
    b = io.BytesIO(); im.save(b, format="PNG", optimize=True); return b.getvalue()

def make_og():
    im = Image.open(next((OUT / "assets/img").glob("img-2444ee6e.jpg"))).convert("RGB")  # bright private-office photo
    W, H = 1200, 630
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    # brand strip with the real wordmark
    logo = next(p for p in (OUT / "assets/img").glob("workspace-by-emlen-*.png") if Image.open(p).size == (640, 85))
    lg = Image.open(logo).convert("RGBA")
    strip = Image.new("RGBA", (W, 150), (255, 255, 255, 235))
    lg = lg.resize((int(lg.width * 0.78), int(lg.height * 0.78)), Image.LANCZOS)
    strip.alpha_composite(lg, (56, (150 - lg.height) // 2))
    base = im.convert("RGBA"); base.alpha_composite(strip, (0, H - 150))
    b = io.BytesIO(); base.convert("RGB").save(b, format="JPEG", quality=84, optimize=True, progressive=True)
    write("assets/img/og-image.jpg", b.getvalue())

# ----------------------------------------------------------------------------------------------- per-page patches
LINKS_HTML = ('<li><a href="/">Home</a></li><li><a href="/workspaces/">Workspaces</a></li>'
              '<li><a href="/managed-office/south-bangalore/">Managed offices</a></li>'
              '<li><a href="/managed-office/one-person-office/">One Person Office</a></li>')


VALUE_PLUS = '<svg class="we-value-plus" viewBox="0 0 48 48" aria-hidden="true" focusable="false"><line class="we-q-horizontal" x1="3" y1="24" x2="45" y2="24"/><line class="we-q-vertical" x1="24" y1="3" x2="24" y2="45"/></svg>'

def founder_values():
    """(title, copy, shared-module key prefix) for each trust value-prop card.

    The key prefix lets every page that renders these cards mark them
    data-we-shared, so an edit in the admin's Shared Content panel reaches
    every one of them on the live site without a rebuild."""
    values = [
        ("No Deception in Dealing", "Straightforward conversations and honest dealings.", "module_experience_value1"),
        ("No Unnecessary Constraints", "Flexible workspace options built around your business.", "module_experience_value2"),
        ("No Compromise on Quality", "A workplace designed for a dependable everyday experience.", "module_experience_value3"),
        ("No Hidden Terms & Charges", "Clear pricing and transparent terms, so you know what to expect before committing.", "module_experience_value4"),
    ]
    return values

def founder_note():
    photo = base64.b64decode("UklGRlIEAABXRUJQVlA4IEYEAABwGwCdASpgAGAAPrVQn0wnJKKiK5J8KOAWiWUAyGO26lfPjQ+CFtcvjo+0IIZ9I06vhok0NmBdxvp0WEDgDtymMWfsqvsy84u7CXbMl4foxvYEq9aIA0FrLp7sXH+fsFqouPMlKb3phNEB2nJRumNn/+Ub8SvcidL5At+pY2GhrcKIO2eHVA37Lp8G4e1dZ4o2xsdpDvvjsyiw69eLKBsxBHKYWNHWa8m79hmERUuTHbcsclKHdi9/mCrlEsNpyEDcicNdzEmgeX+P50nLUBFdNhQ0Xagx14URCgqsxpmFph3IAAAA/v5gAtNMgHygIYURU85l1JzTCXSCVIUAPzCPa8dTWGDc+P/zx4ZUIZMNbEuY7Dc9nEC7b5+OVmdrwvZB+U92Mp0oKxShT+2008u384MmqfjUbSf+JBVKarcAK6HcURlBFp0MrLQZKlYARjyFdIT6oeGL/QQXzFTKhutgMEnZW6KWSHM/nXVJ0TT4ufrt/UwJ5JZdsDEl+80dZQ0yNFw+j7onnHrdJ0zWCJWApYHV7JjlsXoiAGCgvvS2aIRBWgWu93X0l/JKB1Na2ZQaMrcKXH3VGF0sq0KIcNQ4NjTju7bYwR2yoUMGVj0C18C20pRJ59LEe/CaPIEPJLUX/wtz0NEjP2DSnf2kjbip8SzdlWjI0uujs4f2USq9wD/EuA0itp84J8/1Ku9f9bW/6pDLDcws6krYPBW1BenL6PHORxP/kIAWANQRDrMiWnaHEmdWzh6daIQFgBb2K4SLy9l/b8+8ThrH0XRUQEYS1jPAhiu2s9FP95k4tPf7ZXEqTDsBTlkdNQpMrNNTqLpEbMTSi5iELI9YrkS9P+6T7XpDtMuXd2aRhx/KImW5hpU2QByY8hwZzTmvuXEtLFnQ+QBb1EvUmxedeWK4zrkqC7UTvSJd1nUa47LgPOz0SZAcfrMu0Hf+oGWE/0HHKPUema0B94rV8a4HMHKWrbrarPNYfAvrm0V5qiXzSSWARLohvCQuH8NKqML+0IDrB8r1X3BTdaJfmOivmuu7ync1CrnCofAGiu6U5CWi+cgv8QEH0z2pPuhGwJ7K/YXGP0Yt5cYOGYJaq6Kr9ucLIchoRn4Fq6/hDl1or6ryII3Vvdu50etYCJ4K4IMSRt3HNUgmo1e8jl97L+nQ+E/e2uw7CUqVtFVwHAFwY7vMZ0mCPCejDRU+8u+xp9ph09gXiypWn/ShOBu5CebSBJY7HWyyIdh39EYdS4s2qYySYRSyhuzodwnyfdj3JgD7F/uYvKOZSwjdDSdpevdNxAmYvCXDWQyPq786SMahQwN6CVo45RPOZ/9wzn6evT1ejtI1ugz/Gwh0+FwGFz+/AiLny3A6B7H3F8A5UcCx9nsUBVf+nuuf5iCUCmbzGcD6zO8ihXEOTOe/YTD90C02ywLRUxTVJGJzW2V2H0XdAdgNWgq7Q0hHMoAAAA==")
    portrait = "/assets/img/amaan-mirza-" + sha(photo) + ".webp"
    write(portrait.lstrip("/"), photo)
    note = ('<aside class="we-founder-note" aria-label="A note from the founder">'
            '<div class="we-founder-person"><img src="'+portrait+'" alt="Amaan Mirza" width="96" height="96" loading="lazy">'
            '<div><strong>Amaan Mirza</strong><span>Founder, Workspace by Emlen</span></div></div>'
            '<p>Our team has helped 109+ companies set up their offices. We believe finding the right workspace should be straightforward, flexible and built around your business, without compromising on quality.</p></aside>')
    return note

def founder_enquiry(body, key):
    """Keep original page-specific forms and unify trust content beside them."""
    values = founder_values()
    note = founder_note()
    section_id = {"home":"enquire","workspaces":"enquiry","category":"why-us"}.get(key) or ("why-us" if key in ONE_PERSON_STYLE_KEYS else None)
    if section_id is None:
        raise SystemExit("founder_enquiry: unknown page key " + key)
    pattern = r'<section\b(?=[^>]*\bid="'+section_id+r'")[^>]*>[\s\S]*?</section>'
    match = re.search(pattern, body)
    if not match:
        raise SystemExit("Founder enquiry section missing: "+key)
    section = match.group(0)
    # The homepage is the canonical trust heading and introduction.
    section = re.sub(r'<h2(?:\s[^>]*)?>[\s\S]*?</h2>', '<h2>A workspace partner for <em>your business growth.</em></h2>', section, count=1)
    section = re.sub(r'(<h2>A workspace partner for <em>your business growth.</em></h2>)\s*<p(?:\s[^>]*)?>[\s\S]*?</p>', lambda m:m[1]+'<p class="we-shared-enquiry-intro">Move in to a fully managed office, scale at your pace and stay focused on your business.</p>', section, count=1)
    section = section.replace("Enquire about an office", "Enquire about a workspace").replace("Successful Years", "Years of Experience")
    if key in ("home","workspaces"):
        originals = [
            ("Move in, hassle-free", "A ready-to-use workspace so your team can get started without the usual setup work."),
            ("Flexible &amp; scalable", "Choose a space for today, with room to adapt as your business grows."),
            ("A team that supports you", "From setup to everyday workspace needs, our team is here to help."),
        ]
        for (old_title, old_copy), (title, copy, _) in zip(originals, values):
            section = rep(section, "<h3>"+old_title+"</h3>", VALUE_PLUS+"<h3>"+title+"</h3>", label="enquiry value title "+key)
            section = rep(section, old_copy, copy, label="enquiry value copy "+key)
        title, copy, value_key = values[-1]
        card_body = (VALUE_PLUS+'<h3 data-we-shared="'+value_key+'_title">'+html.escape(title)
                     +'</h3><p data-we-shared="'+value_key+'_copy">'+html.escape(copy)+'</p>')
        if key == "home":
            marker = '<div class="eq-c eq-s">'
            section = section.replace(marker, '<div class="eq-c">'+card_body+'</div>'+marker, 1)
        else:
            section = rep(section, '</article>\n</div>\n<div class="stats-grid">', '</article><article class="benefit-card glass">'+card_body+'</article>\n</div>\n<div class="stats-grid">', label="fourth enquiry value")
    else:
        cards = '<div class="we-enquiry-values">'+''.join(
            '<article class="we-enquiry-value">'+VALUE_PLUS+'<h3 data-we-shared="'+value_key+'_title">'+html.escape(title)
            +'</h3><p data-we-shared="'+value_key+'_copy">'+html.escape(copy)+'</p></article>'
            for title, copy, value_key in values)+'</div>'
        marker = '<div class="metrics">' if key=="category" else '<div class="stat-grid">'
        section = rep(section, marker, cards+marker, label="enquiry values "+key)
    section, n = re.subn(r'4\.9(?:\s*<span class="star">[\s\S]*?</span>)?', '500+', section, count=1)
    if n != 1:
        raise SystemExit("Enquiry metric missing: "+key)
    section = rep(section, "Rated on Google", "Seats", label="seats metric "+key)
    # The supplied founder reference says 109+ assisted companies. Keep the
    # public metric and note consistent, rather than mixing it with 81+.
    section = rep(section, "81+", "109+", label="companies metric "+key)
    section, n = re.subn(r'(?:Businesses Trust Us|Companies Trust Us)(</(?:p|span)>\s*</div>\s*</div>)', lambda m:"Companies Assisted"+m.group(1)+note, section, count=1)
    if n != 1:
        raise SystemExit("Founder note placement marker missing: "+key)
    if key in ("category",) + ONE_PERSON_STYLE_KEYS:
        # Keep existing review markup/JS intact for rollback and preserve its
        # content, but present the founder introduction beside the form instead.
        section = section.replace('class="testimonial"', 'class="testimonial we-retired-enquiry-review"')
    return body[:match.start()]+section+body[match.end():]

def home_photo_solutions(body):
    """Homepage-only category matrix matching the original Emlen offering."""
    products = {p["name"]: p for group in SOLUTION_GROUPS for p in group["products"]}
    groups = HOME_SOLUTION_GROUPS
    icon_shapes = {
        "One-Person Office": '<circle cx="12" cy="7" r="3"/><path d="M5 21v-3a7 7 0 0 1 14 0v3Z"/>',
        "Small Team Office": '<circle cx="9" cy="7" r="3"/><path d="M2 20v-2a7 7 0 0 1 14 0v2M17 4a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5v2"/>',
        "Large Team Office": '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><circle cx="12" cy="19" r="2"/><path d="m10 7-3 3m7-3 3 3m0 4-3 3m-4 0-3-3"/>',
        "Full Floor Office": '<path d="M3 3h18v18H3ZM3 12h10V3m0 9h8m-8 0v9M7 12v9"/>',
        "Dedicated Desk": '<rect x="4" y="3" width="12" height="9" rx="1"/><path d="M10 12v4m-4 0h8M2 17h20M4 17v5m16-5v5"/>',
        "Day Pass": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18m-13 6 3 3 5-5"/>',
        "Coworking Access Plans": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8m-8 4h5"/>',
        "Private Offices": '<path d="M3 21h18M6 21V3h12v18M14 12h1"/>',
        "Day Office": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M7 2v4m10-4v4M3 9h18m-9 3v4l3 2"/>',
        "Virtual Office": '<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M8 21h8m-4-4v4m-5-9 5-4 5 4v3H7Z"/>',
        "Meeting Rooms": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 3h4m-4 18h4M3 10v4m18-4v4"/>',
        "Training Rooms": '<rect x="3" y="3" width="18" height="11" rx="1"/><path d="M12 14v4m-4 3 4-3 4 3M7 7h10m-10 3h6"/>',
        "Event Space": '<path d="m3 21 4-13 9 9-13 4ZM14 3v3m7 3-3 1m-1-6 2-2m-7 10 2-3"/>',
        "Managed Offices": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h2m4 0h2M8 11h2m4 0h2M8 15h2m4 0h2M10 21v-3h4v3"/>',
        "Enterprise & GCC": '<path d="M3 21V7h8v14m2 0V3h8v18M6 11h2m-2 4h2m8-8h2m-2 4h2m-2 4h2M2 21h20"/>',
    }
    parts = ['<section class="feat home-photo-solutions" id="why" aria-labelledby="home-solutions-title"><div class="home-solutions-wrap"><h2 id="home-solutions-title">What are you <span class="red">looking for?</span></h2><p class="home-solutions-intro">Find the workspace that fits your business.</p><div class="home-solutions-groups">']
    arrow = '<span class="home-solution-arrow" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></span>'
    category_destinations = {
        "managed-office": "/managed-office/south-bangalore/",
        "coworking": "/solutions/#coworking-spaces",
        "meeting-events": "/solutions/#meeting-events",
        "virtual-office": "/solutions/#additional-solutions",
        "on-demand": "/solutions/#flexible-offices",
        "enterprise": "/solutions/#managed-enterprise",
    }
    category_arrow = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>'
    # Match the approved 20 December layout: six categories and four tiles
    # per category. Each 2x2 panel remains an independent card.
    for group_id, title, entries in groups:
        if len(entries) != 4:
            raise SystemExit("Homepage categories must contain exactly four tiles: " + group_id)
        parts.append('<section class="home-solution-group" aria-labelledby="home-title-'+group_id+'"><h3 id="home-title-'+group_id+'"><a class="home-solution-category-link" href="'+html.escape(category_destinations[group_id],quote=True)+'"><span>'+html.escape(title)+'</span>' + category_arrow + '</a></h3><div class="home-solution-tiles">')
        for entry in entries:
            name, key = entry[:2]
            icon_key = key or entry[2]
            # Historical enquiry-only concepts have no dedicated product URL.
            # Send them to the enquiry page, never to a missing product route.
            href = products[key]["href"] if key else "/enquiry/"
            icon = ''  # Restore the earlier text-first card design; category arrow remains visible.
            label = ' aria-label="'+html.escape(name+' — enquire about availability',quote=True)+'"' if not key else ''
            parts.append('<a class="home-solution-tile" href="'+html.escape(href,quote=True)+'"'+label+'>'+icon+'<h3><span>'+html.escape(name)+'</span>'+arrow+'</h3></a>')
        parts.append('</div></section>')
    parts.append('</div></div></section>')
    pattern = r'<section\b(?=[^>]*\bid="why")[^>]*>[\s\S]*?</section>'
    body, count = re.subn(pattern, lambda _: "".join(parts), body, count=1)
    if count != 1:
        raise SystemExit("Homepage solution section marker changed")
    return body

def home_amenities(body):
    groups = [
        ('hero-tags hero-tags--mid', "<div class=\"hero-tags hero-tags--mid home-amenities\" role=\"group\" aria-label=\"Additional workspace amenities\"><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--m hero-tag--a\" style=\"--y:.34;--t:12s;--dl:-7s;--rot:-2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6ZM17 11h1\"/></svg><span class=\"hero-tag__label\">Printer &amp; scanner</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Printing and scanning facilities for your office needs.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--m hero-tag--b\" style=\"--y:.82;--t:13s;--dl:-8s;--rot:2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><rect x=\"7\" y=\"7\" width=\"10\" height=\"10\" rx=\"2\"/><path d=\"M10 3h4m-4 18h4M3 10v4m18-4v4\"/></svg><span class=\"hero-tag__label\">Meeting &amp; conference rooms</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Dedicated meeting rooms for business meetings and presentations.</span></span></span></span></button></div>"),
        ('hero-tags', "<div class=\"hero-tags home-amenities\" role=\"group\" aria-label=\"Workspace amenities\"><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--l hero-tag--a\" style=\"--x:2vw;--k:0;--t:9s;--dl:-0s;--rot:-2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M2 8a16 16 0 0 1 20 0M5 12a11 11 0 0 1 14 0m-11 4a6 6 0 0 1 8 0\"/><circle cx=\"12\" cy=\"20\" r=\"1\"/></svg><span class=\"hero-tag__label\">High-speed Wi-Fi</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">High-speed internet for coworking and private offices.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--l hero-tag--b\" style=\"--x:5vw;--k:0.5;--t:10s;--dl:-1s;--rot:2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m13 2-9 12h7l-1 8 10-12h-7Z\"/></svg><span class=\"hero-tag__label\">Power backup</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Power backup to keep your workspace running.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--l hero-tag--c\" style=\"--x:3vw;--k:1;--t:11s;--dl:-2s;--rot:-2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M9 4l3 3 3-3M9 20l3-3 3 3\"/></svg><span class=\"hero-tag__label\">Air conditioning &amp; heating</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Comfortable offices with air conditioning and heating.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--r hero-tag--a\" style=\"--x:3vw;--k:0.06;--t:9s;--dl:-3s;--rot:2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"6\" r=\"3\"/><path d=\"M5 15v-1a7 7 0 0 1 14 0v1M3 16h18v5H3Z\"/></svg><span class=\"hero-tag__label\">Reception &amp; waiting area</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Dedicated reception and waiting areas for business visitors.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--r hero-tag--b\" style=\"--x:5vw;--k:0.52;--t:10s;--dl:-4s;--rot:-2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 8h14v6a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6Zm14 1h2a3 3 0 0 1 0 6h-2M7 2v3m5-3v3\"/></svg><span class=\"hero-tag__label\">Unlimited tea &amp; coffee</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Tea and coffee throughout the workday.</span></span></span></span></button><button type=\"button\" aria-expanded=\"false\" class=\"hero-tag hero-amenity hero-tag--r hero-tag--c\" style=\"--x:2.5vw;--k:0.96;--t:11s;--dl:-5s;--rot:2deg\"><span class=\"hero-tag__card\"><span class=\"hero-amenity__head\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.65\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><rect x=\"3\" y=\"3\" width=\"18\" height=\"18\" rx=\"4\"/><path d=\"M9 17V7h4a3 3 0 0 1 0 6H9\"/></svg><span class=\"hero-tag__label\">Parking facilities</span></span><span class=\"hero-tag__more\"><span class=\"hero-tag__inner\"><span class=\"hero-tag__desc\">Most of our workspace locations provide parking.</span></span></span></span></button></div>"),
    ]
    for cls, markup in groups:
        pattern = r'<div class="' + re.escape(cls) + r'"[^>]*>[\s\S]*?</div>'
        body, count = re.subn(pattern, lambda _: markup, body, count=1)
        if count != 1:
            raise SystemExit("Homepage amenity marker changed: " + cls)
    # Compact phone labels are visual-only; retain the full accessible name.
    short_labels = [
        ("Printer &amp; scanner", "Printer &amp; scanner"),
        ("Meeting &amp; conference rooms", "Meeting rooms"),
        ("High-speed Wi-Fi", "Fast Wi-Fi"),
        ("Power backup", "Power backup"),
        ("Air conditioning &amp; heating", "AC and heater"),
        ("Reception &amp; waiting area", "Reception"),
        ("Unlimited tea &amp; coffee", "Tea &amp; coffee"),
        ("Parking facilities", "Parking"),
    ]
    for full, short in short_labels:
        original = '<span class="hero-tag__label">' + full + '</span>'
        body = rep(body, original, original + '<span class="hero-tag__short-label" aria-hidden="true">' + short + '</span>', label="compact mobile amenity label")
    return body + "<script>\n(function(){\n  function setup(){\n    const tags=[...document.querySelectorAll('button.hero-amenity')];\n    function open(tag){tags.forEach(t=>t.setAttribute('aria-expanded',String(t===tag)));}\n    function close(tag){tag.setAttribute('aria-expanded','false');}\n    const pressed=new WeakMap();\n    tags.forEach(tag=>{\n      tag.addEventListener('pointerdown',e=>{pressed.set(tag,{type:e.pointerType,expanded:tag.getAttribute('aria-expanded')==='true'});});\n      tag.addEventListener('pointercancel',()=>pressed.delete(tag));\n      tag.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&matchMedia('(hover:hover)').matches)open(tag);});\n      tag.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch'&&!tag.matches(':focus-visible'))close(tag);});\n      tag.addEventListener('focus',()=>{if(!pressed.has(tag)&&tag.matches(':focus-visible'))open(tag);});\n      tag.addEventListener('blur',()=>{if(!tag.matches(':hover')||!matchMedia('(hover:hover)').matches)close(tag);});\n      tag.addEventListener('click',e=>{const press=pressed.get(tag);pressed.delete(tag);if((press?.type||e.pointerType)==='mouse'&&matchMedia('(hover:hover)').matches){open(tag);return;}const expanded=press?press.expanded:tag.getAttribute('aria-expanded')==='true';if(expanded)close(tag);else open(tag);});\n      tag.addEventListener('keydown',e=>{if(e.key==='Escape'){close(tag);e.stopPropagation();}});\n    });\n    document.addEventListener('pointerdown',e=>{if(!e.target.closest('.hero-amenity'))tags.forEach(close);});\n  }\n  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',setup,{once:true});else setup();\n})();\n</script>"

def patch_home(b):
    b = rep(b, 'Coworking, private offices and meeting rooms &mdash; ready wherever your business takes you.', 'Coworking, private offices and meeting rooms, ready wherever your business takes you.', label="home hero punctuation")
    b = rep(b, 'Your workspace, in your pocket. Book, manage and stay connected with the Emlen community from one simple app.', 'Manage your workspace services in one place with the Emlen App.', label="Emlen app description")
    b = rep(b, '<li>Book a space in a few taps</li><li>Manage your plan and visits</li><li>Stay in touch with the Emlen team</li>', '<li>Book day passes</li><li>Book meeting and conference rooms</li><li>Raise support tickets</li><li>Access your invoices</li>', label="Emlen app modules")
    # Remove the unfinished download controls, retaining the Day Pass offer and CTA.
    b, count = re.subn(r'<div class="ap-bt">\s*<a[^>]*>Download for iOS</a>\s*<a[^>]*>Download for Android</a>\s*</div>', '', b, count=1)
    if count != 1:
        raise SystemExit("Day Pass app download marker changed")
    # The hero illustration ("the overhead, dismantling" / "steady & simple") now lives
    # directly in source/pages/home/master.html as the .ill-l/.ill-r composition, so it
    # is authored and reviewed in one place rather than injected here at build time.
    b = rep(b, '<a class="brand" href="#"><img', '<a class="brand" href="/" aria-label="Workspace by Emlen home"><img', label="home brand")
    b = rep(b, '<a href="#why">Solutions</a><a href="#locations">Locations</a><a href="#">Resources</a><a href="#">About Us</a>',
            '<a href="/workspaces/">Solutions</a><a href="#locations">Locations</a><a href="/workspaces/#faqs">Resources</a><a href="#why">About Us</a>',
            label="home nav")
    # Static clientele: reuse the twelve equal 120x60 cells of the existing logo asset.
    clientele = re.compile(r'<div class="cl" aria-label="Clientele"><div class="cl-cap">([^<]+)</div><div class="cl-marq"><div class="cl-track"><img class="cl-logo-strip" src="([^"]+)"[^>]*><img class="cl-logo-strip"[^>]*></div></div></div>')
    names = ["Asego","DocPulse","Semantic WebTech","Skaas","GPSTEK","Upman Placements","Ambition Foreign Education","Airborne Visa","Ultra Biochem India","Usha","Yellow Diamond","Ornate Solar"]
    def static_clientele(m):
        tiles = ''.join('<li class="cl-logo-cell" style="--logo-index:'+str(i)+'"><img src="'+m.group(2)+'" alt="'+html.escape(name,quote=True)+'" width="1440" height="60" decoding="async"></li>' for i,name in enumerate(names))
        return '<div class="cl" aria-label="Clientele"><div class="cl-cap">Trusted by companies</div><ul class="cl-logo-grid">'+tiles+'</ul></div>'
    b, n = clientele.subn(static_clientele, b, count=1)
    if n != 1:
        raise SystemExit("Clientele strip marker changed")
    # Location discovery: editorial introduction and compact photo-first cards.
    start = b.index('<section class="lc" id="locations">')
    end = b.index('</section>', start) + len('</section>')
    locations = b[start:end]
    locations = rep(locations, '<span class="eb">Our locations</span>', '', label="location eyebrow")
    locations = rep(locations, 'Four workspaces across South Bengaluru. Pick the one closest to your team.', 'Explore our flexible workspace locations and find the right space for your business.', label="international location copy")
    locations = rep(locations, '</p></div><div class="lc-tr"', '</p><label class="lc-picker"><span>Location</span><select id="lcLocation" aria-label="Choose a workspace location"><option value="">All locations</option><option value="location-jayanagar">Jayanagar, Bangalore</option><option value="location-jp-nagar">JP Nagar, Bangalore</option><option value="location-bannerghatta-road">Bannerghatta Road, Bangalore</option><option value="location-arekere">Arekere, Bangalore</option><option value="location-birmingham">Birmingham, United Kingdom</option></select></label></div><div class="lc-rail"><div class="lc-tr"', label="location discovery layout")
    locations = locations.replace(', Bengaluru</p>', ', Bangalore</p>')
    locations = rep(locations, '<span class="lk-e">Explore this workspace</span>', '', count=4, label="remove location card eyebrow")
    def location_cta(match):
        name = match.group(1)
        return '<a class="lk-c" href="/workspaces/"><span>Explore this workspace</span><i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></i></a>'
    locations, count = re.subn(r'<a class="lk-c"[^>]*aria-label="Get directions to ([^"]+)"[^>]*>[\s\S]*?</a>', location_cta, locations)
    if count != 4:
        raise SystemExit("Location CTA markers changed")
    # Stable property codes; preserve the existing locality addresses.
    for name, code in [('Jayanagar', 'WE 1001'), ('JP Nagar', 'WE 1002'), ('Bannerghatta Road', 'WE 1003'), ('Arekere', 'WE 1004')]:
        locations = rep(locations, '<h3>'+name+'</h3>', '<h3>'+code+'</h3>', label="workspace property code")
    # Birmingham has no confirmed address or property photo in the current source.
    # Use a deliberately labelled photo placeholder, not an unrelated property photo.
    birmingham = (
        '<article class="lk" id="location-birmingham">'
        '<div class="lc-photo-placeholder" role="img" aria-label="Birmingham workspace photo coming soon">'
        '<span>Workspace by Emlen</span><strong>Birmingham</strong><small>Photos coming soon</small></div>'
        '<div class="lk-g"><h3>WE - 1111</h3><p class="lk-a">Birmingham, United Kingdom</p>'
        '<a class="lk-c" href="/workspaces/"><span>Explore this workspace</span><i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></i></a></div></article>'
    )
    locations = rep(locations, '</article></div></div></section>', '</article>'+birmingham+'</div></div></section>', label="Birmingham workspace card")
    controls = '<div class="lc-controls"><button type="button" id="lcPrev" aria-label="Previous workspace"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg></button><button type="button" id="lcNext" aria-label="Next workspace"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></button></div>'
    locations = rep(locations, '</article></div></div></section>', '</article></div>'+controls+'</div></div></section>', label="location carousel controls")
    b = b[:start] + locations + b[end:]
    b = rep(b, '<div class="tm-hd rv"><span class="bar"></span>', '<div class="tm-hd rv">', label="remove yellow testimonials marker")
    b = rep(b, '<div class="eq-l rv"><span class="bar"></span>', '<div class="eq-l rv">', label="remove yellow homepage enquiry marker")
    old_rail = r"<script>\(function\(\)\{var t=document.getElementById\('lcTr'\),bar=document.getElementById\('lcBar'\);[\s\S]*?</script>"
    rail = (SRC / "pages/home/location-discovery.js").read_text(encoding="utf-8")
    b, count = re.subn(old_rail, lambda _: '<script>'+rail+'</script>', b)
    if count != 1:
        raise SystemExit("Location carousel script marker changed")
    # lead handling
    b = rep(b, "var send=CONFIG.leadEndpoint?fetch(CONFIG.leadEndpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}).then(function(r){if(!r.ok)throw new Error('bad')}):new Promise(function(r){setTimeout(r,600)});",
            "var send=EmlenLead.submit(payload,{intro:'Hello Workspace by Emlen, I would like help finding a workspace.'});", label="home send")
    b = rep(b, " send.then(function(){$('dname').textContent=",
            " send.then(function(res){if(res&&res.mode==='whatsapp'){var dm=document.querySelector('#mdone .mp');if(dm)dm.textContent='WhatsApp has opened with your details. Please press Send there so our team receives them.'}$('dname').textContent=",
            label="home then")
    b = rep(b, "if(CFG.leadEndpoint){fetch(CFG.leadEndpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){if(!r.ok)throw 0;done()}).catch(function(){alert('Something went wrong. Please try again.')})}else done()",
            "var sb=f.querySelector('button[type=submit]'),lbl=sb.textContent;sb.disabled=true;sb.textContent='Sending\\u2026';"
            "EmlenLead.submit(d,{intro:'Hello Workspace by Emlen, I would like a callback about a workspace.'}).then(function(res){sb.disabled=false;sb.textContent=lbl;"
            "if(res&&res.mode==='whatsapp'){var op=box.querySelector('.ok p');if(op)op.textContent='WhatsApp has opened with your details. Please press Send there so our team receives them.'}done()})"
            ".catch(function(){sb.disabled=false;sb.textContent='Could not send. Try again';setTimeout(function(){sb.textContent=lbl},3500)})",
            label="home eqForm")
    footer = (
        '<footer class="sl-footer"><div class="sl-in">'
        '<div><img class="sl-brand" src="LOGO" alt="Workspace by Emlen" width="640" height="85">'
        '<p style="margin-top:14px">Managed private offices and flexible workspaces across South Bengaluru.</p></div>'
        f'<nav aria-label="Site"><h4>Explore</h4><ul class="sl-row">{LINKS_HTML}</ul></nav>'
        f'<div><h4>Contact</h4><ul class="sl-row"><li><a href="tel:{PHONE_TEL}">{PHONE_PRETTY}</a></li><li><a href="#enquire">Enquire now</a></li></ul>'
        '<small style="margin-top:16px">&copy; Workspace by Emlen. All rights reserved.</small></div>'
        '</div></footer>\n')
    return b + footer

def patch_workspaces(b):
    # Replace the redundant carousel with the approved stacked solutions catalogue.
    start = '<section class="section" id="spaces">'
    end = '<section class="section" id="locations">'
    if b.count(start) != 1 or b.count(end) != 1 or b.index(start) >= b.index(end):
        raise SystemExit("Workspaces section markers changed; refusing an unsafe edit")
    solutions = """<section class="section" id="solutions" aria-labelledby="weSolutionsTitle">
<div class="container we-solutions">
  <h2 class="section-title" id="weSolutionsTitle">Explore our <span class="accent">workspace solutions.</span></h2>
  <p class="we-solutions-intro">Find the right space for the way you work, from a private office to a space for your entire team.</p>
  <div class="we-solutions-tabs" role="tablist" aria-label="Workspace solutions">
    <button type="button" class="we-solution-tab" id="we-sol-tab-0" role="tab" aria-selected="true" aria-controls="we-sol-panel" data-category="Private Office">Private Office</button>
    <button type="button" class="we-solution-tab" id="we-sol-tab-1" role="tab" aria-selected="false" aria-controls="we-sol-panel" tabindex="-1" data-category="Coworking">Coworking</button>
    <button type="button" class="we-solution-tab" id="we-sol-tab-2" role="tab" aria-selected="false" aria-controls="we-sol-panel" tabindex="-1" data-category="Meeting Rooms">Meeting Rooms</button>
    <button type="button" class="we-solution-tab" id="we-sol-tab-3" role="tab" aria-selected="false" aria-controls="we-sol-panel" tabindex="-1" data-category="Additional">Additional</button>
  </div>
  <div class="we-solutions-list" id="we-sol-panel" role="tabpanel" aria-labelledby="we-sol-tab-0" tabindex="0"></div>
</div>
</section>
<dialog id="weOfferDialog" aria-labelledby="weOfferTitle" aria-describedby="weOfferIntro">
  <button class="we-offer-close" type="button" aria-label="Close offer form"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  <h3 id="weOfferTitle">Unlock your <span>offer.</span></h3>
  <p id="weOfferIntro">Tell us what you need and our team will help you explore the best available offer for your workspace.</p>
  <div class="we-offer-selection" id="weOfferSelection"></div>
  <form class="we-form" id="weOfferForm">
    <div class="we-field we-offer-wide"><label for="weOfferFirst">Full name</label><input id="weOfferFirst" name="name" autocomplete="name" placeholder=" " required maxlength="80"></div>
    <div class="we-field"><label for="weOfferMobile">Mobile number</label><input id="weOfferMobile" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder=" " required maxlength="24"></div>
    <div class="we-field"><label for="weOfferEmail">Email (optional)</label><input id="weOfferEmail" name="email" type="email" autocomplete="email" placeholder=" " maxlength="180"></div>
    <button type="submit" class="we-offer-wide">Unlock offer</button>
    <p class="form-status we-offer-wide" id="weOfferStatus" role="status" aria-live="polite" hidden></p>
  </form>
</dialog>
"""
    # Location follows Amenities; the solutions catalogue follows Location.
    b = b[:b.index(start)] + b[b.index(end):]
    after_location = '<section class="section" id="testimonials">'
    if b.count(after_location) != 1 or b.index(end) >= b.index(after_location):
        raise SystemExit("Workspaces location/testimonials markers changed")
    insert_at = b.index(after_location)
    b = b[:insert_at] + solutions + b[insert_at:]
    b = rep(b, '<p class="hp-sub">Flexible, professional and fully equipped spaces designed to help your business grow.</p>',
            '<p class="hp-sub">Flexible, Ready to Use Spaces for Teams of Any Size.</p>', label="approved workspaces hero subtitle")
    # Remove decorative section rules and the superseded hero eyebrow, not
    # meaningful dividers, category icons, links or copy punctuation.
    b = rep(b, '<p class="hp-eyebrow">FLEXIBLE WORKSPACE SOLUTIONS</p>', '', label="remove Workspaces hero eyebrow")
    b, rules = re.subn(r'<div\b(?=[^>]*\bclass="eyebrow-line")[^>]*>\s*</div>', '', b)
    if rules < 6:
        raise SystemExit("Expected Workspaces decorative heading rules")
    # Remove the gallery editorial heading and copy, keeping the gallery and its controls.
    gallery_head = r'(<section class="section" id="photos">\s*<div class="container">)\s*<div class="split-head we-ph__head">[\s\S]*?(?=<div class="we-gal" id="weGal">)'
    b, gallery_heads = re.subn(gallery_head, r'\1\n', b, count=1)
    if gallery_heads != 1:
        raise SystemExit("Workspaces gallery header marker changed")
    b = b.replace('<section class="section" id="photos">', '<section class="section" id="photos" aria-label="Workspace photo gallery">', 1)
    # Simplify the amenities dialog without losing its accessible name or dismissal.
    b = rep(b, 'aria-labelledby="amenityModalTitle"', 'aria-label="All amenities"', label="amenities dialog name")
    b, modal_titles = re.subn(r'<div>\s*<h2\b[^>]*\bid="amenityModalTitle"[^>]*>[\s\S]*?</h2>\s*</div>', '', b, count=1)
    if modal_titles != 1:
        raise SystemExit("Amenities dialog heading marker changed")
    b = rep(b, '<button class="we-am__more we-pop__close" id="closeAmenities" type="button" aria-label="Close all amenities">Close<svg', '<button class="we-amenities-dismiss" id="closeAmenities" type="button" aria-label="Close all amenities"><svg', label="icon-only amenities close")
    b, modal_notes = re.subn(r'<p>\s*<svg\b[^>]*>[\s\S]*?</svg>Facilities and access may vary by office and plan\. Confirm specific amenities when you enquire\.</p>', '', b, count=1)
    if modal_notes != 1:
        raise SystemExit("Amenities dialog note marker changed")
    # Amenities drawer preserves the original easing, stagger, focus and dismissal.
    b = rep(b, "card.animate([{transform:flip(fromR,to),opacity:.4,borderRadius:'26px'},{transform:'none',opacity:1,borderRadius:'36px'}],{duration:760,easing:'cubic-bezier(.17,.82,.17,1)'})", "card.animate([{transform:'translateX(100%)'},{transform:'translateX(0)'}],{duration:760,easing:'cubic-bezier(.17,.82,.17,1)'})", label="amenities drawer entry")
    b = rep(b, "card.animate([{transform:'none',opacity:1},{transform:flip({left:hr.left,top:hr.top,width:Math.max(hr.right,gr.right)-hr.left,height:gr.bottom-hr.top},to),opacity:0}],{duration:480,easing:'cubic-bezier(.4,0,.2,1)',fill:'forwards'})", "card.animate([{transform:'translateX(0)'},{transform:'translateX(100%)'}],{duration:480,easing:'cubic-bezier(.4,0,.2,1)',fill:'forwards'})", label="amenities drawer exit")
    # Keep the first span's textContent exactly as before: the existing category handler reads it.
    category_icons = [["Private Office","<path d=\"M3 13h18v3H3zM5 16v5m14-5v5M8 13V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v8M8 8h8\"/>"],["Coworking","<circle cx=\"12\" cy=\"7\" r=\"3\"/><path d=\"M6 21v-3a6 6 0 0 1 12 0v3M5 5a3 3 0 0 0 0 6m14-6a3 3 0 0 1 0 6M2 21v-4a4 4 0 0 1 4-4m16 8v-4a4 4 0 0 0-4-4\"/>"],["Meeting Rooms","<rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M7 3v4m10-4v4M3 10h18m-12 5h6m-8 3h2m6 0h2\"/>"],["Event Space","<rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M7 3v4m10-4v4M3 10h18m-9 2 1.2 2.4 2.8.4-2 1.9.5 2.8-2.5-1.3-2.5 1.3.5-2.8-2-1.9 2.8-.4Z\"/>"],["Day Pass","<path d=\"M3 7h18v3a2 2 0 0 0 0 4v3H3v-3a2 2 0 0 0 0-4Z M14 7v2m0 2v2m0 2v2\"/>"],["Virtual Office","<path d=\"M3 21h18M5 21V7h8v14M13 21V3h6v18M8 10h2m-2 4h2m-2 4h2m6-11h1m-1 4h1m-1 4h1\"/>"]]
    pill_match = re.search(r'<div class="we-pills"[^>]*>[\s\S]*?</div>', b)
    if not pill_match:
        raise SystemExit("Workspaces category pills marker changed")
    pills = pill_match.group(0)
    for label, paths in category_icons:
        old_label = '<span>'+label+'</span>'
        svg = '<svg class="hp-category-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+paths+'</svg>'
        new_label = '<span class="hp-category-content">'+svg+'<span class="hp-category-label">'+label+'</span></span>'
        pills = rep(pills, old_label, new_label, label="workspaces category: "+label)
    # Use the existing lightbox state machine, not a second modal implementation.
    for label in ("Private Office", "Coworking", "Meeting Rooms"):
        pills, count = re.subn(r'(<button\b[^>]*)(>\s*<span class="hp-category-content">(?:(?!</button>)[\s\S])*?<span class="hp-category-label">'+re.escape(label)+r'</span>)', r'\1 aria-haspopup="dialog" aria-controls="lightbox"\2', pills, count=1)
        if count != 1:
            raise SystemExit("Missing gallery category trigger: "+label)
    b = b[:pill_match.start()] + pills + b[pill_match.end():]
    # Preview gallery tabs open the selected category, even if it is already active.
    # The lightbox's own category tabs only switch photos within the open dialog.
    dock_click = "el.addEventListener('click',e=>{const b=e.target.closest('button[data-cat]');if(b)setCat(b.dataset.cat);});"
    b = rep(b, dock_click, "if(el===gDock)el.querySelectorAll('button[data-cat]').forEach(btn=>{btn.setAttribute('aria-haspopup','dialog');btn.setAttribute('aria-controls','lightbox');});\n  el.addEventListener('click',e=>{const b=e.target.closest('button[data-cat]');if(!b)return;setCat(b.dataset.cat);if(el===gDock)openLB(0,b);});", label="gallery dock opens lightbox")
    gallery_anchor = "document.fonts&&document.fonts.ready.then(()=>syncDocks(false));"
    b = rep(b, gallery_anchor, gallery_anchor + """
const heroGalleryMap={'Private Office':'Private Offices','Coworking':'Coworking','Meeting Rooms':'Meeting Rooms'};
document.addEventListener('we:hero-gallery',e=>{
  const trigger=e.detail.trigger,k=heroGalleryMap[e.detail.label];
  if(k&&gallery[k]){setCat(k);openLB(0,trigger);}
});
""", label="hero gallery bridge")
    b = rep(b, "  setTimeout(()=>{const e=$('#enquiry');if(e)e.scrollIntoView(", "  if(['Private Office','Coworking','Meeting Rooms'].includes(label)){document.dispatchEvent(new CustomEvent('we:hero-gallery',{detail:{label,trigger:btn}}));return;}\n  setTimeout(()=>{const e=$('#enquiry');if(e)e.scrollIntoView(", label="hero category opens lightbox")

    b = rep(b, 'Choose your <span class="accent">ideal location.</span>',
            'Explore our <span class="accent">We 1001 workspace.</span>', label="location heading")
    b, removed = re.subn(r'<p\b[^>]*class="we-lc__copy"[^>]*>[\s\S]*?</p>', '', b, count=1)
    if removed != 1:
        raise SystemExit("Workspaces location description marker changed")
    # Remove redundant map chrome and the address while preserving map and directions.
    for obsolete_class in ("we-lc__maptop", "we-lc__mapbot"):
        b, removed = re.subn(r'<div class="'+obsolete_class+r'">[^\n]*?</div>', '', b, count=1)
        if removed != 1:
            raise SystemExit("Location map chrome marker changed: "+obsolete_class)
    b = rep(b, '<p class="we-lc__addr" style="--k:2">${esc(l.address)}</p>', '', label="remove location photo address")
    b = rep(b, "$('#mapAreaLabel').textContent=l.name;$('#mapExternalLink').href=locUrl(l);", "", label="remove obsolete map label bindings")
    # Reorganize the existing 16 amenity tiles into three meaningful columns.
    # Keep all original icons and content and preserve the existing modal controls.
    tile_marker = "  all.querySelectorAll('.we-pop__tile').forEach(c=>{"
    categories = """  const amenityGroups=[
    {title:'Work & technology',keys:['wifi','meeting','booth','print','power']},
    {title:'Comfort & convenience',keys:['lounge','pantry','ac','locker']},
    {title:'Site services & security',keys:['reception','parking','clean','security']},
    {title:'Community & events',keys:['outdoor','event','community']}
  ];
  const amenityTiles=new Map([...all.children].map(el=>[el.dataset.key,el]));
  all.replaceChildren();
  amenityGroups.forEach((group,g)=>{
    const column=document.createElement('section');column.className='we-pop__column';column.style.setProperty('--g',g);
    const heading=document.createElement('h3');heading.className='we-pop__category';heading.textContent=group.title;
    const items=document.createElement('div');items.className='we-pop__column-items';
    group.keys.forEach((key,step)=>{
      const tile=amenityTiles.get(key);if(!tile)return;
      tile.style.setProperty('--g',g);tile.style.setProperty('--step',step);items.appendChild(tile);
    });
    column.append(heading,items);all.appendChild(column);
  });
"""
    b = rep(b, tile_marker, categories + tile_marker, label="amenity categories")
    b = rep(b, '<a class="we-brand" href="#top" aria-label="Workspace by Emlen home">', '<a class="we-brand" href="/" aria-label="Workspace by Emlen home">', label="ws brand")
    b = rep(b, '<a href="#locations">Locations</a><a href="#faqs">Resources</a><a href="#enquiry">About Us</a>',
            '<a href="/managed-office/south-bangalore/">Managed offices</a><a href="#locations">Locations</a><a href="#faqs">Resources</a><a href="/#why">About Us</a>', label="ws nav")
    # scroll-spy used every nav href as a CSS selector; cross-page links ("/#why", "/managed-office/...") threw and
    # aborted the rest of the script (liquid nav highlight, pills, ...). Only observe in-page "#" links.
    b = rep(b, "const links=[...nav.querySelectorAll('.we-nav__links a')];\n    const io=",
            "const links=[...nav.querySelectorAll('.we-nav__links a')].filter(a=>(a.getAttribute('href')||'').charAt(0)==='#');\n    const io=", label="ws spy")
    b = rep(b, "status.hidden=false;status.textContent='Preview only: the form looks ready, but no enquiry has been sent. Connect a CRM or email service before publishing.';status.scrollIntoView({block:'nearest',behavior:'smooth'});",
            "const msg=['Hello Workspace by Emlen, I would like a callback about workspace options.','Name: '+name.value.trim(),'Phone: '+phone.value.trim(),'Team size: '+($('#team').value||'Not specified'),'Workspace type: '+($('#type').value||'Not specified'),'Requirements: '+($('#message').value.trim()||'None')].join('\\n');"
            "EmlenLead.deliver(msg,{source:'workspaces',name:name.value.trim(),phone:phone.value.trim(),teamSize:$('#team').value,workspaceType:$('#type').value,requirements:$('#message').value.trim()},status).then(()=>{status.scrollIntoView({block:'nearest',behavior:'smooth'})}).catch(()=>{status.scrollIntoView({block:'nearest',behavior:'smooth'})});",
            label="ws form")
    b = rep(b, "<footer>\n<div class=\"container footer-inner\"><span>© Workspace by Emlen. Flexible workspace solutions.</span><a href=\"#top\">Back to top</a></div>\n</footer>",
            f"<footer>\n<div class=\"container footer-inner\"><span>© Workspace by Emlen. Flexible workspace solutions.</span>"
            f"<nav aria-label=\"Site\"><ul class=\"sl-row\">{LINKS_HTML}</ul></nav><a href=\"#top\">Back to top</a></div>\n</footer>", label="ws footer")
    # Existing solutionData contains extracted first-party image URLs and descriptions.
    catalogue_script = r"""(()=>{
  const section=document.querySelector('#solutions');
  if(!section||typeof solutionData==='undefined')return;
  const tabs=[...section.querySelectorAll('[role=tab]')],panel=section.querySelector('[role=tabpanel]');
  const symbol=path=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+path+'</svg>';
  const tick=symbol('<path d="m5 12 4 4L19 6"/>');
  const arrow='<svg class="we-action-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';
  const privateHighlights=[
    ['For one person','Private workspace','Move-in ready'],
    ['For small teams','Dedicated office','Managed support'],
    ['For growing teams','Flexible setup','Room to grow'],
    ['For larger teams','Dedicated floor','Tailored options']
  ];
  // Sample daily equivalents from the existing placeholder monthly prices (30 days, rounded).
  // Hourly/booking services retain their original units. Do not treat these as approved rates.
  const examplePrices={
    'Private Office':['£270 / day','£600 / day','£1,500 / day','£3,330 / day'],
    'Coworking':['£200 / day','£100 / day','£500 / day'],
    'Meeting Rooms':['£800 / hour','£1,500 / hour'],
    'Additional':['£35 / day','£1,500 / day','£5,000 / booking','£2,500 / day']
  };
  let active=0;
  function render(index){
    active=index;const category=tabs[index].dataset.category;
    tabs.forEach((tab,i)=>{tab.setAttribute('aria-selected',String(i===index));tab.tabIndex=i===index?0:-1;});
    panel.setAttribute('aria-labelledby',tabs[index].id);
    panel.innerHTML=solutionData[category].map((item,i)=>{
      const features=category==='Private Office'?privateHighlights[i]:item.chips;
      const dailyEquivalent=category==='Private Office'||(category==='Coworking'&&i<2)||(category==='Additional'&&(i===0||i===3));
      const rateLabel=dailyEquivalent?'Sample daily equivalent':'Sample rate';
      return '<article class="we-solution-row" style="--row-index:'+i+'"><div class="we-solution-image"><img src="'+esc(item.img)+'" alt="'+esc(item.name)+'" loading="lazy" width="480" height="320"></div><div class="we-solution-content"><header class="we-solution-heading"><h3>'+esc(item.name)+'</h3><p class="we-solution-desc">'+esc(item.desc)+'</p></header><div class="we-solution-highlights">'+features.map(label=>'<span><i>'+tick+'</i>'+esc(label)+'</span>').join('')+'</div><div class="we-solution-bottom"><div class="we-solution-rate-copy"><p class="we-solution-pricing">'+rateLabel+' <span>'+esc(examplePrices[category][i])+'</span></p><p class="we-solution-hook">Talk with us for a better offer.</p></div><button type="button" class="lx-btn we-solution-cta" aria-haspopup="dialog" aria-controls="weOfferDialog" data-solution="'+i+'">Unlock offer '+arrow+'</button></div></div></article>';
    }).join('');
  }
  tabs.forEach((tab,i)=>{
    tab.addEventListener('click',()=>render(i));
    tab.addEventListener('keydown',e=>{
      let target=i;
      if(e.key==='ArrowRight')target=(i+1)%tabs.length;
      else if(e.key==='ArrowLeft')target=(i+tabs.length-1)%tabs.length;
      else if(e.key==='Home')target=0;else if(e.key==='End')target=tabs.length-1;else return;
      e.preventDefault();render(target);tabs[target].focus();
    });
  });
  const dialog=document.querySelector('#weOfferDialog'),form=document.querySelector('#weOfferForm');
  const first=document.querySelector('#weOfferFirst'),mobile=document.querySelector('#weOfferMobile'),email=document.querySelector('#weOfferEmail'),status=document.querySelector('#weOfferStatus'),submit=form.querySelector('button[type=submit]');
  let selected=null,trigger=null,sending=false;
  panel.addEventListener('click',e=>{
    const button=e.target.closest('[data-solution]');if(!button)return;
    const category=tabs[active].dataset.category,item=solutionData[category][Number(button.dataset.solution)];if(!item)return;
    selected={category,name:item.name};trigger=button;
    form.reset();mobile.setCustomValidity('');first.setCustomValidity('');
    status.hidden=true;status.textContent='';submit.disabled=false;sending=false;
    document.querySelector('#weOfferSelection').textContent=item.name+' · Jayanagar';
    dialog.showModal();first.focus({preventScroll:true});
  });
  dialog.querySelector('.we-offer-close').addEventListener('click',()=>{if(!sending)dialog.close()});
  dialog.addEventListener('cancel',e=>{if(sending)e.preventDefault()});
  dialog.addEventListener('click',e=>{if(e.target!==dialog||sending)return;const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()});
  dialog.addEventListener('close',()=>{if(trigger?.isConnected)trigger.focus({preventScroll:true});});
  [first,mobile].forEach(field=>field.addEventListener('input',()=>field.setCustomValidity('')));
  form.addEventListener('submit',e=>{
    e.preventDefault();if(sending||!selected)return;
    if(!first.value.trim()){first.setCustomValidity('Enter your full name.');first.reportValidity();return;}
    const digits=mobile.value.replace(/\D/g,'');
    if(!/^\+?[\d\s()-]+$/.test(mobile.value.trim())||digits.length<8||digits.length>15){mobile.setCustomValidity('Enter a valid mobile number.');mobile.reportValidity();return;}
    const payload={source:'workspaces-unlock-offer',name:first.value.trim(),phone:mobile.value.trim(),email:email.value.trim(),workspaceType:selected.category,office:selected.name,location:'Jayanagar'};
    const intro='Hello Workspace by Emlen, I would like to explore the best available offer for '+selected.name+'.';
    const message=window.EmlenLead.format(payload,intro);
    sending=true;submit.disabled=true;status.hidden=false;status.textContent='Sending…';
    window.EmlenLead.deliver(message,payload,status).then(result=>{
      sending=false;submit.disabled=true;
      if(result.mode==='api')status.textContent='Thanks! Our team will contact you with pricing and available options.';
    }).catch(()=>{sending=false;submit.disabled=false;});
  });
  render(0);
})();"""
    # Run inside the original script closure, where solutionData and esc are defined.
    catalogue_marker = '/* ---- Workspaces section: carousel of private offices + "Office spaces at {location}" ---- */'
    b = rep(b, catalogue_marker, catalogue_script + "\n" + catalogue_marker, label="solutions catalogue initialization")
    return b

def patch_category(b):
    b = rep(b, '<h1>Premium Flexible Private Offices in <span class="red">South Bangalore</span> for Growing Companies</h1>', '<h1>Premium Flexible <span class="red">Private Offices</span> for Growing Companies</h1>', label="managed office hero headline")
    # The existing One-Person Office card used to open the enquiry form, despite a full
    # destination page being available. Preserve the card's visuals and fix its route.
    b = rep(b,
            '<a aria-label="Enquire about One-Person Office" class="office-tile tile-1" data-anchor="one-person-office" data-office="One-Person Office" href="#enquiry" id="one-person-office">',
            '<a aria-label="Explore One-Person Office" class="office-tile tile-1" data-anchor="one-person-office" href="/managed-office/one-person-office/" id="one-person-office">',
            label="cat one-person card link")
    b = rep(b, '<a class="brand" href="#top" aria-label="Workspace by Emlen">', '<a class="brand" href="/" aria-label="Workspace by Emlen home">', label="cat brand")
    # browsers compile pattern="" with the `v` flag, where ( ) and a bare - inside [...] are syntax errors -> validation silently dropped
    b = rep(b, r'pattern="[0-9+()\s-]{8,20}"', r'pattern="[0-9+\s\-\(\)]{8,20}"', count=2, label="cat pattern")
    b = rep(b, "const sendWhatsApp=(msg,status)=>{const url='https://wa.me/919814953954?text='+encodeURIComponent(msg);const opened=window.open(url,'_blank','noopener,noreferrer');if(!opened){status.textContent='WhatsApp popup was blocked. Please allow popups and submit again.';}else{status.textContent='WhatsApp opened with your details. Please press Send there to complete your request.';} };",
            "const sendWhatsApp=(msg,status,payload)=>EmlenLead.deliver(msg,payload||{},status).catch(()=>{});", label="cat sendWA")
    b = rep(b, "sendWhatsApp(msg,$('#enquiry-status'));",
            "sendWhatsApp(msg,$('#enquiry-status'),{source:'category-south-bangalore',name:f.elements.namedItem('fullName').value,phone:f.elements.namedItem('phone').value,email:f.elements.namedItem('email').value,teamSize:f.elements.namedItem('team').value,interest:f.elements.namedItem('interest').value,detail:f.elements.namedItem('detail').value});", label="cat enquiry")
    b = rep(b, "sendWhatsApp(msg,status);",
            "sendWhatsApp(msg,status,{source:'category-checklist',name:f.elements.name.value,phone:f.elements.phone.value,teamSize:f.elements.team.value});", label="cat checklist")
    # placeholder / "preview" copy that must not ship
    b = rep(b, "Description pending final approved copy.", "Tell us what your team needs and we will help you shape the office around it.", label="cat pending copy")
    b = rep(b, '<p class="form-note" id="enquiry-status" role="status">Submitting opens WhatsApp with your enquiry ready to send; no data is stored on this preview page.</p>', '<p class="form-note" id="enquiry-status" role="status" hidden></p>', label="empty enquiry status until submission")
    b = rep(b, "The PDF downloads to your device. This preview does not store your details; WhatsApp opens only if you opt in.", "The PDF downloads to your device. We only contact you if you opt in above.", label="cat checklist note")
    b = rep(b, "status.textContent='Your office checklist is downloading. This static page does not store contact details.';",
            "status.textContent='Your office checklist is downloading.';", label="cat dl text")
    b = rep(b, '<li><a href="#faq">FAQs</a></li></ul></div><div><h4>Contact</h4>',
            '<li><a href="#faq">FAQs</a></li></ul></div><div><h4>More from Emlen</h4><ul><li><a href="/">Home</a></li><li><a href="/workspaces/">Workspaces</a></li>'
            '<li><a href="/managed-office/one-person-office/">One Person Office</a></li></ul></div><div><h4>Contact</h4>', label="cat footer")
    return b

from site_builder.pages.one_person import apply_approved_sections
from site_builder.components.forms import apply_shared_forms, standardise_contact_fields, align_enquiry_fields
from site_builder.components.cards import apply_shared_cards
from site_builder.components.footer import apply_shared_footer
from site_builder.pages.managed_office import patch_managed_review
from site_builder.components.polish import apply_site_polish

def patch_one_person(b):
    # Offer hierarchy: headline before the terms, with the label first.
    offer_order = r'(<div class="ticket-meta">\s*<span class="ticket-kicker">Special offer</span>)\s*(<span class="ticket-small">[^<]+</span>)\s*</div>\s*(<div class="ticket-title">[\s\S]*?</div>)'
    b, offer_count = re.subn(offer_order, r'\1</div>\n      \3\n      \2', b, count=1)
    if offer_count != 1:
        raise SystemExit("One Person Office hero offer marker changed")
    b = rep(b, '<h1 id="heroTitle">One Person Office</h1>', '<h1 id="heroTitle"><span class="red">One Person</span> Office</h1>', label="one person hero accent")
    b = rep(b, '<a aria-label="Workspace by Emlen home" class="brand" href="#home">', '<a aria-label="Workspace by Emlen home" class="brand" href="/">', label="sol brand")
    nav_old = '<a href="#locations">Locations</a><a href="#options">Workspaces</a><a href="#benefits">Benefits</a><a href="#why-us">Why us</a><a href="#faqs">FAQs</a>'
    nav_new = '<a class="nav-extra" href="/managed-office/south-bangalore/">All offices</a>' + nav_old
    b = rep(b, nav_old, nav_new, count=2, label="sol nav")
    b = rep(b, 'where=locationField.value;error.textContent=\'\';if(!name){', 'where=locationField.value;error.style.color=\'\';error.textContent=\'\';if(!name){', label="sol err reset")
    b = rep(b, r"const url='https://wa.me/919814953954?text='+encodeURIComponent(fields.join('\n'));window.open(url,'_blank','noopener,noreferrer');});",
            r"EmlenLead.deliver(fields.join('\n'),{source:'one-person-office',name:name,phone:phone,email:email,location:where,office:office.value,timeline:document.getElementById('timeline').value,requirements:other.value.trim()},null)"
            r".then(function(r){if(r.mode==='api'){error.style.color='#0a7a3b';error.textContent='Thanks, we have your request. Our team will call you shortly.'}})"
            r".catch(function(){error.style.color='';error.textContent='We could not send your request. Please try again or call +91 98149 53954.'});});", label="sol deliver")
    b = rep(b, '<div class="footer-links"><a href="#options">Office options</a>',
            '<div class="footer-links"><a href="/">Home</a><a href="/workspaces/">Workspaces</a><a href="/managed-office/south-bangalore/">All managed offices</a><a href="#options">Office options</a>', label="sol footer")
    return b

def patch_duplicated_page(b, key, hero_accent, has_offer=True):
    """Shared patch for every page built by duplicating One-Person Office's
    own master.html (see ONE_PERSON_STYLE_KEYS). Mirrors patch_one_person's
    structural fixups exactly -- nav, footer, brand link, error reset and
    the lead-source tag -- parameterized only by this page's own key and
    its hero h1 accent markup, since the rest of the markup is byte-
    identical to One-Person Office by construction."""
    if has_offer:
        # Offer hierarchy: headline before the terms, with the label first.
        offer_order = r'(<div class="ticket-meta">\s*<span class="ticket-kicker">Special offer</span>)\s*(<span class="ticket-small">[^<]+</span>)\s*</div>\s*(<div class="ticket-title">[\s\S]*?</div>)'
        b, offer_count = re.subn(offer_order, r'\1</div>\n      \3\n      \2', b, count=1)
        if offer_count != 1:
            raise SystemExit(key + " hero offer marker changed")
    b = rep(b, hero_accent[0], hero_accent[1], label=key + " hero accent")
    b = rep(b, '<a aria-label="Workspace by Emlen home" class="brand" href="#home">', '<a aria-label="Workspace by Emlen home" class="brand" href="/">', label="sol brand")
    nav_old = '<a href="#locations">Locations</a><a href="#options">Workspaces</a><a href="#benefits">Benefits</a><a href="#why-us">Why us</a><a href="#faqs">FAQs</a>'
    nav_new = '<a class="nav-extra" href="/managed-office/south-bangalore/">All offices</a>' + nav_old
    b = rep(b, nav_old, nav_new, count=2, label="sol nav")
    b = rep(b, 'where=locationField.value;error.textContent=\'\';if(!name){', 'where=locationField.value;error.style.color=\'\';error.textContent=\'\';if(!name){', label="sol err reset")
    b = rep(b, r"const url='https://wa.me/919814953954?text='+encodeURIComponent(fields.join('\n'));window.open(url,'_blank','noopener,noreferrer');});",
            r"EmlenLead.deliver(fields.join('\n'),{source:'" + key + r"',name:name,phone:phone,email:email,location:where,office:office.value,timeline:document.getElementById('timeline').value,requirements:other.value.trim()},null)"
            r".then(function(r){if(r.mode==='api'){error.style.color='#0a7a3b';error.textContent='Thanks, we have your request. Our team will call you shortly.'}})"
            r".catch(function(){error.style.color='';error.textContent='We could not send your request. Please try again or call +91 98149 53954.'});});", label="sol deliver")
    b = rep(b, '<div class="footer-links"><a href="#options">Office options</a>',
            '<div class="footer-links"><a href="/">Home</a><a href="/workspaces/">Workspaces</a><a href="/managed-office/south-bangalore/">All managed offices</a><a href="#options">Office options</a>', label="sol footer")
    return b

def patch_private_office(b):
    return patch_duplicated_page(b, "private-office",
        ('<h1 id="heroTitle">Private Offices</h1>', '<h1 id="heroTitle"><span class="red">Private</span> Offices</h1>'))

def make_duplicated_page_patch(key, headline, has_offer=True):
    """Build a PATCHES[key] function for a page duplicated from One-Person
    Office's master.html, reddening all but the headline's last word (the
    same split used on One-Person Office and Private Office)."""
    words = headline.split()
    red = " ".join(words[:-1]) if len(words) > 1 else words[0]
    black = words[-1] if len(words) > 1 else ""
    old = '<h1 id="heroTitle">' + headline + '</h1>'
    new = '<h1 id="heroTitle"><span class="red">' + red + '</span>' + (' ' + black if black else '') + '</h1>'
    return lambda b: patch_duplicated_page(b, key, (old, new), has_offer=has_offer)

PATCHES = dict(home=patch_home, workspaces=patch_workspaces, category=patch_category)
PATCHES["one-person"] = patch_one_person
PATCHES["private-office"] = patch_private_office
PATCHES["small-team-office"] = make_duplicated_page_patch("small-team-office", "Small Team Office")
PATCHES["large-team-office"] = make_duplicated_page_patch("large-team-office", "Large Team Office")
PATCHES["full-floor-office"] = make_duplicated_page_patch("full-floor-office", "Full Floor Office")

# ----------------------------------------------------------------------------------------------- main


DEDICATED_ENQUIRY_FORM = (ROOT / "packages/static/forms/enquiry.html").read_text(encoding="utf-8")


def brochure_component(property_guide=False):
    """One brochure layout and enquiry dialog, with the appropriate PDF per page."""
    brochure_form = DEDICATED_ENQUIRY_FORM.replace("weDedicatedEnquiry", "weBrochureEnquiry").replace("dedicated", "brochure").replace("Let's talk", "Free workspace guide").replace("Enquire about an office", "Download your brochure").replace("Tell us what you need and our team will get in touch shortly.", "Complete the form to download your brochure.").replace("Request a callback", "Download brochure")
    # The brochure flow deliberately overrides this copy, so it must never be
    # patched back to the generic enquiry text by the live shared-modules feed.
    for key in ("module_form_kicker", "module_form_heading", "module_form_intro", "module_form_cta"):
        brochure_form = brochure_form.replace(' data-we-shared="'+key+'"', '')
    # A guide request needs only three contact fields; don't collect office preferences twice.
    brochure_form = re.sub(r'<div class="field-grid">[\s\S]*?</div><p class="we-brochure-privacy">', '''<div class="field-grid we-short-lead-fields">
    <div class="we-field field full"><label for="brochureFirst">Full name</label><input id="brochureFirst" name="name" autocomplete="name" placeholder=" " required maxlength="120"></div>
    <div class="we-field"><label for="brochureWhatsApp">WhatsApp number</label><input id="brochureWhatsApp" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder=" " required maxlength="32"></div>
    <div class="we-field"><label for="brochureEmail">Email</label><input id="brochureEmail" name="email" type="email" autocomplete="email" placeholder=" " required maxlength="160"></div>
    </div><p class="we-brochure-privacy">''', brochure_form, count=1)
    content = """<section class="we-brochure-section" id="find-fit" aria-labelledby="weBrochureTitle"><div class="we-brochure-wrap">
    <div class="we-brochure-copy"><h2 id="weBrochureTitle">Before signing up for an office, <em>check these first.</em></h2>
    <button type="button" class="we-brochure-download" id="weBrochureOpen" aria-haspopup="dialog">Download brochure <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg></button></div>
    <div class="we-brochure-action"><ul class="we-brochure-benefits" aria-label="What you can learn from the brochure"><li>Avoid unexpected deposits and setup costs</li><li>Plan your move-in and save setup time</li><li>Understand what your monthly rent includes</li><li>Choose flexible terms that suit your team</li></ul></div></div></section>
    <template id="weBrochureTemplate"><dialog id="weBrochureDialog" aria-labelledby="weBrochureDialogTitle"><button class="we-brochure-close" type="button" aria-label="Close brochure form"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button>"""+brochure_form.replace("<h2>", '<h2 id="weBrochureDialogTitle">', 1)+"""<a id="weBrochurePdf" href="/assets/files/workspace-by-emlen-brochure.pdf" download="Workspace-by-Emlen-Brochure.pdf" hidden>Download PDF again</a></dialog></template>
    <script>(function(){
      var trigger=document.getElementById('weBrochureOpen'),template=document.getElementById('weBrochureTemplate'),dialog=null,closing=false,sending=false,previousOverflow='';
      function closeDialog(){
        if(!dialog||closing)return;closing=true;
        var current=dialog;current.classList.remove('is-visible');current.classList.add('is-closing');
        var finish=function(){if(dialog!==current)return;current.close();current.remove();dialog=null;closing=false;sending=false;document.body.style.overflow=previousOverflow;trigger.focus({preventScroll:true});};
        if(matchMedia('(prefers-reduced-motion: reduce)').matches){finish();return;}setTimeout(finish,220);
      }
      trigger.addEventListener('click',function(){
        if(dialog)return;
        document.body.appendChild(template.content.cloneNode(true));dialog=document.getElementById('weBrochureDialog');
        var current=dialog,form=current.querySelector('form'),status=current.querySelector('[role=status]'),pdf=current.querySelector('#weBrochurePdf'),submit=form.querySelector('[type=submit]');
        previousOverflow=document.body.style.overflow;document.body.style.overflow='hidden';current.showModal();
        requestAnimationFrame(function(){requestAnimationFrame(function(){if(dialog===current&&!closing)current.classList.add('is-visible');});});
        current.querySelector('.we-brochure-close').addEventListener('click',closeDialog);
        current.addEventListener('cancel',function(e){e.preventDefault();closeDialog();});
        current.addEventListener('click',function(e){if(e.target!==current)return;var r=current.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeDialog();});
        form.addEventListener('submit',function(e){
          e.preventDefault();if(sending||closing||!form.reportValidity())return;
          if(!window.EmlenLead){status.hidden=false;status.textContent='Please try again or contact our team.';return;}
          var payload=Object.assign({source:'home-brochure'},Object.fromEntries(new FormData(form)));payload.name=payload.name.trim();
          sending=true;submit.disabled=true;
          EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I would like your workspace brochure.'),payload,status).then(function(result){
            if(dialog!==current||closing)return;
            if(pdf){pdf.hidden=false;pdf.click();}
            if(result.mode==='api'){form.reset();status.textContent=pdf?'Thank you. Your brochure is ready to download.':'Thank you. Our team will be in touch shortly.';}
            else{status.textContent=pdf?'Your brochure is ready. Please press Send in WhatsApp to complete your enquiry.':'Please press Send in WhatsApp to complete your enquiry.';}
            status.hidden=false;
          }).catch(function(){}).finally(function(){if(dialog===current&&!closing){sending=false;submit.disabled=false;}});
        });
      });
    })();</script>"""
    if property_guide:
        content = content.replace('class="we-brochure-section" id="find-fit"', 'class="section we-brochure-section" id="property-brochure"', 1)
        content = content.replace('Before signing up for an office, <em>check these first.</em>', 'Get to know <em>WE1001<br>Jayanagar.</em>')
        for before, after in (
            ("Avoid unexpected deposits and setup costs", "Private offices and furnished workspaces at WE 1001"),
            ("Plan your move-in and save setup time", "Coworking and day access at WE 1001, Jayanagar"),
            ("Understand what your monthly rent includes", "Meeting room facilities on site at WE 1001"),
            ("Choose flexible terms that suit your team", "WE 1001's exact location and contact details"),
        ):
            content = content.replace(before, after)
        content = content.replace('/assets/files/workspace-by-emlen-brochure.pdf', '/assets/files/we-1001-jayanagar.pdf').replace('Workspace-by-Emlen-Brochure.pdf', 'WE-1001-Jayanagar.pdf').replace("source:'home-brochure'", "source:'property-brochure',property:'WE 1001 - Jayanagar',location:'Bangalore'")
        content = content.replace("Free workspace guide", "WE 1001 · Jayanagar").replace("Download your brochure", "Download the WE 1001 brochure").replace("Complete the form to download your brochure.", "Explore the workspace, its facilities and location.")
    return content


def location_help_dialog():
    dialog = brochure_dialog("locations-consultation")
    dialog = re.sub(r'<a id="weBrochurePdf"[^>]*>[^<]*</a>', '', dialog, count=1)
    return (dialog.replace("Free workspace guide", "New location enquiry")
        .replace("Download your brochure", "Build an office in your city")
        .replace("Complete the form to download your brochure.", "Tell us where you need an office and our team will get in touch to scope it out.")
        .replace("Download brochure", "Talk with us")
        .replace("Close brochure form", "Close workspace assistance form")
        .replace("I would like your workspace brochure.", "I'd like a managed office built in a new location.")
        .replace("source:'locations-consultation'", "source:'locations-consultation',location:document.getElementById('directoryLocation').selectedOptions[0]?.textContent||''"))


def brochure_dialog(source):
    return brochure_component().split('</section>', 1)[1].replace("source:'home-brochure'", "source:'"+source+"'")


def remove_faq_actions(body):
    """Remove introductory FAQ action links, not question toggles or answer links."""
    def strip(match):
        section = match.group(0)
        return re.sub(r'<a\b[^>]*>(?:\s|<[^>]+>)*(?:Talk to our team|Talk with us|Request a callback|Enquire now|Contact us)\b[\s\S]*?</a>', '', section, flags=re.I)
    return re.sub(r'<section\b(?=[^>]*\bid="(?:faqs?|city-faq)")[^>]*>[\s\S]*?</section>', strip, body, flags=re.I)


def home_brochure(body):
    content = brochure_component()
    pattern = r'<section\b(?=[^>]*\bid="find-fit")[^>]*>[\s\S]*?</section>\s*<script\b[^>]*>\s*var CONFIG=[\s\S]*?</script>'
    body, n = re.subn(pattern, lambda _:content, body, count=1)
    if n != 1:
        raise SystemExit("Homepage calculator markup or script changed")
    return body

def make_workspace_brochure():
    """Create the public brochure from approved site information."""
    from PIL import ImageFont
    image = Image.new("RGB", (1240, 1754), "#ffffff")
    draw = ImageDraw.Draw(image)
    def font(size, bold=False):
        try:
            return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
        except OSError:
            return ImageFont.load_default(size=size)
    red, ink, muted = BRAND_RED, "#161616", "#575757"
    draw.rectangle((0, 0, 1240, 24), fill=red)
    draw.text((84, 88), "workspace", font=font(42, True), fill=red)
    draw.text((349, 88), "by emlen", font=font(42, True), fill=ink)
    draw.text((84, 190), "Workspace,", font=font(86, True), fill=ink)
    draw.text((84, 290), "built for business.", font=font(86, True), fill=red)
    draw.text((88, 410), "Your guide to flexible workspaces", font=font(34), fill=muted)
    draw.line((88, 490, 1152, 490), fill="#e8e3df", width=3)
    draw.text((88, 540), "Explore our solutions", font=font(44, True), fill=ink)
    items = [
        ("Managed offices", "Private and team offices"),
        ("Coworking", "Dedicated desks and access plans"),
        ("Meeting & event spaces", "Meeting rooms and event space"),
        ("Virtual office", "Business address solutions"),
        ("On-demand workspace", "Day offices and day coworking"),
        ("Enterprise & GCC", "Workspace options for larger teams"),
    ]
    for i, (title, desc) in enumerate(items):
        x, y = 88 + (i % 2) * 542, 625 + (i // 2) * 164
        draw.rounded_rectangle((x, y, x+522, y+142), radius=20, fill="#f8f6f4")
        draw.rectangle((x+22, y+27, x+29, y+65), fill=red)
        draw.text((x+45, y+24), title, font=font(27, True), fill=ink)
        draw.text((x+24, y+84), desc, font=font(22), fill=muted)
    draw.text((88, 1140), "Explore our locations", font=font(44, True), fill=ink)
    draw.text((88, 1220), "Bangalore, India", font=font(32, True), fill=ink)
    draw.text((88, 1270), "Jayanagar • JP Nagar • Bannerghatta Road • Arekere", font=font(29), fill=muted)
    draw.text((88, 1345), "Birmingham, United Kingdom", font=font(32, True), fill=ink)
    draw.rectangle((0, 1445, 1240, 1754), fill=ink)
    draw.text((88, 1505), "Find the right workspace for your business.", font=font(35, True), fill="#ffffff")
    draw.text((88, 1570), "+91 98149 53954", font=font(32), fill="#ffffff")
    draw.text((88, 1622), "workspacebyemlen.co.uk/enquiry/", font=font(29), fill="#ffffff")
    draw.text((88, 1684), "Solutions and availability vary by location.", font=font(22), fill="#e7e7e7")
    pdf = OUT / "assets/files/workspace-by-emlen-brochure.pdf"
    pdf.parent.mkdir(parents=True, exist_ok=True)
    guide = Image.new("RGB", (1240, 1754), "#ffffff")
    g = ImageDraw.Draw(guide)
    g.rectangle((0, 0, 1240, 24), fill=red)
    g.text((88, 85), "WORKSPACE BY EMLEN", font=font(34, True), fill=red)
    g.text((88, 170), "Plan your office budget.", font=font(64, True), fill=ink)
    g.text((88, 265), "A practical checklist for comparing workspace options", font=font(30), fill=muted)
    checklist = [
        ("01  Upfront investment", ["Compare deposits, fit-out, furniture and equipment.", "A furnished office may reduce initial setup costs."]),
        ("02  Setup and time", ["Compare installation, internet setup and move-in timelines.", "Ready-to-use offices may save setup time."]),
        ("03  Ongoing expenses", ["Check which utilities, cleaning and maintenance are included.", "Compare recurring charges and additional service fees."]),
        ("04  Flexibility", ["Check notice periods, capacity and expansion options.", "Choose the plan that fits your team and budget."]),
    ]
    for i, (title, lines) in enumerate(checklist):
        y = 365 + i * 255
        g.rounded_rectangle((88, y, 1152, y+220), radius=20, fill="#f8f6f4")
        g.text((115, y+25), title, font=font(36, True), fill=ink)
        for j, line in enumerate(lines):
            g.text((115, y+90+j*43), line, font=font(27), fill=muted)
    g.text((88, 1430), "Compare total costs for your intended period, not just rent.", font=font(28, True), fill=ink)
    g.text((88, 1480), "Inclusions and actual savings vary by location and plan.", font=font(26), fill=muted)
    g.rectangle((0, 1580, 1240, 1754), fill=ink)
    g.text((88, 1622), "Talk to us: +91 98149 53954", font=font(30, True), fill="#ffffff")
    g.text((88, 1673), "workspacebyemlen.co.uk/enquiry/", font=font(27), fill="#ffffff")
    image.save(pdf, "PDF", resolution=150.0, save_all=True, append_images=[guide], title="Workspace by Emlen - Workspace guide")

def make_property_brochure():
    """Generate an overview PDF from the existing Jayanagar property information."""
    from PIL import ImageFont, ImageOps
    image = Image.new("RGB", (1240, 1754), "white")
    draw = ImageDraw.Draw(image)
    def font(size):
        try:
            return ImageFont.truetype("DejaVuSans.ttf", size)
        except OSError:
            return ImageFont.load_default(size=size)
    draw.rectangle((0, 0, 1240, 24), fill=BRAND_RED)
    draw.text((90, 100), "WORKSPACE BY EMLEN", font=font(34), fill=BRAND_RED)
    draw.text((90, 188), "Jayanagar workspace", font=font(68), fill="#161616")
    draw.text((90, 285), "WE 1001  |  Jayanagar 3rd Block, Bangalore", font=font(32), fill="#161616")
    photos = sorted((OUT / "assets/img").glob("jayanagar-workspace-*"))
    if photos:
        with Image.open(photos[0]) as photo:
            image.paste(ImageOps.fit(photo.convert("RGB"), (1060, 500)), (90, 365))
    draw.text((90, 915), "Explore WE 1001", font=font(46), fill="#161616")
    for y, line in enumerate(("Furnished private offices", "Coworking and day access", "Meeting and conference facilities")):
        draw.text((100, 1000+y*66), "-  "+line, font=font(34), fill="#161616")
    draw.text((90, 1250), "Visit: Jayanagar 3rd Block, Bangalore.", font=font(34), fill="#161616")
    draw.text((90, 1320), "Ask us about amenities, plans and current availability.", font=font(30), fill="#161616")
    draw.rectangle((0, 1440, 1240, 1754), fill="#161616")
    draw.text((90, 1510), "+91 98149 53954", font=font(38), fill="white")
    draw.text((90, 1582), "workspacebyemlen.co.uk/enquiry/", font=font(32), fill="white")
    destination = OUT / "assets/files/we-1001-jayanagar.pdf"
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, "PDF", resolution=150.0)

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write("assets/js/config.js", CONFIG_JS)
    write("assets/js/site.js", SITE_JS)
    write("assets/css/site.css", SITE_CSS)
    # Keep the cross-page navigation editable independently of the large hand-off pages.
    # Fingerprint navigation assets: nginx caches /assets/ as immutable for a year.
    asset("js", "site-navigation", NAV_SCRIPT)
    asset("css", "site-navigation", NAV_STYLE)
    write("404.html", NOT_FOUND)

    for page in PAGES:
        raw = (SRC / page["src"]).read_text(encoding="utf-8")
        raw = extract_data_uris(raw)
        head, body_tag, body = split_head_body(raw)
        metas = collect_meta(head)
        metas["theme-color"] = "#FFFFFF"
        title = re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()
        title = html.unescape(title).replace(" — Animated Blueprint Hero", "")
        css, font_url = build_css(head, page["key"])
        if page["key"] == "workspaces":
            css += "\n/* Scoped Workspaces refinements */\n" + (SRC / "pages/workspaces/workspaces-refinements.css").read_text(encoding="utf-8")
        if page["key"] == "category":
            # Build-scoped, editable styles for the approved Managed Offices visuals.
            css += "\n/* Approved Managed Offices refinements */\n" + (SRC / "pages/managed-office/approved-refinements.css").read_text(encoding="utf-8")
        if page["key"] in ONE_PERSON_STYLE_KEYS:
            # Keep opacity styling scoped to the Section 7 illustration. Scoped
            # by #how-it-works/#values ids, not page-specific -- shared verbatim
            # by every page built from the same duplicated master.html.
            css += "\n/* One-Person Office illustration refinement */\n" + (SRC / "pages/one-person/illustration-opacity.css").read_text(encoding="utf-8")
            css += "\n/* Approved One-Person Office sections */\n" + (SRC / "pages/one-person/approved-sections.css").read_text(encoding="utf-8")
        if not font_url:
            m = FONT_RE.search(head)
            font_url = html.unescape(m.group(0)) if m else None
        # Apply the same plain page surface last at build time; fingerprint it with the page CSS.
        css += "\n/* Unified white page background */\n" + (SRC / "styles/background.css").read_text(encoding="utf-8")
        css += "\n/* WE Design System typography */\n" + (SRC / "styles/typography.css").read_text(encoding="utf-8")
        css += "\n/* Shared enquiry forms */\n" + (ROOT / "packages/static/forms/forms.css").read_text(encoding="utf-8")
        if page["key"] == "category":
            css += "\n/* Approved sharper illustration cards */\n" + (SRC / "pages/managed-office/highlight-cards.css").read_text(encoding="utf-8")
        css += "\n/* Shared button and pill system */\n" + (ROOT / "packages/static/buttons/buttons.css").read_text(encoding="utf-8")
        css += "\n/* Shared card families */\n" + (ROOT / "packages/static/cards/cards.css").read_text(encoding="utf-8")
        css += "\n/* Shared section families */\n" + (ROOT / "packages/static/sections/sections.css").read_text(encoding="utf-8")
        css += "\n/* Final design consistency */\n" + (SRC / "styles/consistency.css").read_text(encoding="utf-8")
        if page["key"] == "workspaces":
            css += "\n/* Approved plain property hero */\n" + (SRC / "pages/workspaces/property-hero.css").read_text(encoding="utf-8")
            # Reuse the homepage guide component without loading unrelated homepage styles.
            guide_css = (SRC / "pages/home/photo-solutions.css").read_text(encoding="utf-8").split("/* Compact editorial download banner:", 1)[1]
            css += "\n/* Shared brochure component */\n/* Compact editorial download banner:" + guide_css.replace("#find-fit", "#property-brochure")
            css += "\nhtml#we-site body #property-brochure .we-brochure-wrap{width:var(--container);max-width:none}\n"
        if page["key"] == "category":
            css += "\n/* Client-approved Managed Offices review */\n" + (SRC / "pages/managed-office/managed-review.css").read_text(encoding="utf-8")
        css += "\n/* Cross-page client refinements */\n" + (SRC / "styles/site-polish.css").read_text(encoding="utf-8")
        css += "\n/* Shared quadrant highlight cards (reference v3) */\n" + (ROOT / "packages/static/cards/quadrant-highlights.css").read_text(encoding="utf-8")
        if page["key"] == "home":
            css += "\n/* Homepage location discovery rail */\n" + (SRC / "pages/home/location-discovery.css").read_text(encoding="utf-8")
            css += "\n/* Homepage photographic solution groups */\n" + (SRC / "pages/home/photo-solutions.css").read_text(encoding="utf-8")
        if page["key"] in ("home", "workspaces"):
            css += "\n/* Shared brochure enquiry dialog */\n" + (ROOT / "packages/static/dialogs/brochure-dialog.css").read_text(encoding="utf-8")
        # Exact brand red for all solid brand accents, including interaction states.
        # Preserve intentional gradient stops and semantic contrast/error colors.
        css = normalize_brand_red(css)
        css = re.sub(r'#(?:ad1419|d81b1f|d51a1e|d91c20|dc1a20|d71920|bd151a|af1c22)\b', BRAND_RED, css, flags=re.I)
        if page["key"] == "home":
            home_landing_css = css
        if page["key"] == "category":
            category_benefits_css = css
        css_path = asset("css", page["key"], css)
        body = PATCHES[page["key"]](body)
        if page["key"] in ONE_PERSON_STYLE_KEYS:
            body = apply_approved_sections(body)
        if page["key"] == "category":
            # Replace the single full-width blueprint with two complete SVG scenes.
            # Fail closed if the original source marker changes rather than shipping
            # a partial edit. Editable SVG and hover code live in source/.
            illustration = (SRC / "pages/managed-office/split-illustration.html").read_text(encoding="utf-8")
            svg_pattern = r'<svg aria-label="Architectural line drawing of a modern managed office"[^>]*>(?s:.*?)</svg>'
            body, replaced = re.subn(svg_pattern, lambda _: illustration, body, count=1)
            if replaced != 1:
                raise SystemExit("managed offices illustration marker changed; refusing unsafe build")
            # Increase maximum height of the responsive GSAP pinned Benefits card.
            # Keep the exact pinned animation and 3-strip viewport calculation.
            old_measure = "cardH=Math.round(clamp(stageH-3*strip,200,420));"
            if body.count(old_measure) != 1:
                raise SystemExit("benefits pinned-stage measurement changed; refusing unsafe build")
            body = body.replace(old_measure, "cardH=Math.round(clamp(stageH-3*strip,250,480));")
            highlights = (SRC / "pages/managed-office/highlight-cards.html").read_text(encoding="utf-8")
            cards_pattern = r'<div class="cards">\s*(?:<article class="card">[\s\S]*?</article>\s*){4}</div>'
            body, replaced = re.subn(cards_pattern, lambda _: highlights, body, count=1)
            if replaced != 1:
                raise SystemExit("Managed Offices hero cards marker changed")
            hover = (SRC / "pages/managed-office/highlight-cards.js").read_text(encoding="utf-8")
            body += "\n<script>\n" + hover + "\n</script>\n"
        # The old dark-footer logo is white. Reuse the exact colour header logo on white.
        if page["key"] in ("category",) + ONE_PERSON_STYLE_KEYS:
            logo_tag = re.search(r'<img\b[^>]*\bclass="brand-logo"[^>]*>', body)
            if not logo_tag:
                raise SystemExit("missing brand logo for white footer")
            logo_path = re.search(r'\bsrc="([^"]+)"', logo_tag.group(0)).group(1)
            footer_tag = re.compile(r'<img\b[^>]*\bclass="(?:ft-logo|footer-logo)"[^>]*>')
            body, changed = footer_tag.subn(lambda m: re.sub(r'\bsrc="[^"]+"', lambda _: 'src="' + logo_path + '"', m.group(0)), body, count=1)
            if changed != 1:
                raise SystemExit("missing footer logo for white footer")
        body = apply_shared_cards(body, page["key"])
        body = apply_shared_forms(body, page["key"])
        if page["key"] == "workspaces":
            body = rep(body, '<section class="section" id="highlights">', '<section class="section we-property-about" id="property-about" aria-label="About our Jayanagar workspace"><div class="container"><p>Located in Jayanagar 3rd Block, Bangalore, our WE 1001 workspace brings together furnished private offices, coworking spaces and meeting rooms in a professional setting. Whether you work independently or manage a growing team, explore flexible workspace options with everyday office essentials.</p><button type="button" class="we-property-more" id="wePropertyMore" aria-haspopup="dialog" aria-controls="wePropertyDrawer">View more<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></button></div></section><section class="section" id="highlights">', label="property overview after gallery")
            body = rep(body, '<section class="section" id="testimonials">', brochure_component(property_guide=True)+'<section class="section" id="testimonials">', label="brochure after locations")
        body = apply_shared_footer(body, page["key"])
        if page["key"] == "category":
            body = patch_managed_review(body)
        body = apply_site_polish(body, page["key"])
        body = founder_enquiry(body, page["key"])
        if page["key"] == "home":
            body = home_amenities(body)
            body = home_photo_solutions(body)
            body = home_brochure(body)
        # Inline vector handset instead of a platform-dependent telephone glyph.
        phone_icon = '<svg class="we-phone-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.1-8.7A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7l.7 3.1a2 2 0 0 1-.6 2.1L8 10.2a16 16 0 0 0 5.8 5.8l1.3-1.2a2 2 0 0 1 2.1-.6l3.1.7a2 2 0 0 1 1.7 2Z"/></svg>'
        body, phone_count = re.subn(r'(?:☎(?:\ufe0f)?|&#9742;|&#x260e;)(?:\s|&nbsp;|&#160;)*Call now', lambda _: phone_icon+' <span>Call now</span>', body, flags=re.I)
        if page["key"] == "category" and phone_count != 1:
            raise SystemExit("Managed Offices phone glyph marker changed")

        # Preserve selected workspace details when the existing quote and guided-finder buttons open the enquiry.
        if page["key"] == "workspaces":
            body = rep(body, "const e=$('#enquiry');if(e)e.scrollIntoView({behavior:motion()});setTimeout(()=>{const n=$('#name');if(n)n.focus({preventScroll:true});},650);", "const q=new URLSearchParams({city:'Bangalore',property:l.name,interest:name});location.assign('/enquiry/?'+q);", label="property quote destination")
        if page["key"] in ONE_PERSON_STYLE_KEYS:
            _sol = duplicated_page_solution_param(page["url"])
            body = rep(body, "function goForm(){formArea.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});}", "function goForm(){const q=new URLSearchParams({city:'Bangalore',solution:'"+_sol+"'});if(office.value)q.set('interest',office.value);if(locationField.value)q.set('property',locationField.value);window.location.assign('/enquiry/?'+q);}", label="location enquiry destination")
            body = rep(body, "t&&t.scrollIntoView({behavior:reduced()?'auto':'smooth',block:'start'});", "window.location.assign('/enquiry/?'+new URLSearchParams({city:'Bangalore',solution:'"+_sol+"',interest:msg}));", label="custom setup enquiry destination")
        # Enquiry CTAs use the central route; keep real section navigation and form submissions.
        def enquiry_link(match):
            tag = match.group(0)
            href = "/enquiry/"
            external = False
            if 'id="dpCta"' in tag:
                href = "https://hub.workspacebyemlen.com/book"
                external = True
            elif page["key"] == "category":
                href += "?solution=managed-office"
            elif page["key"] in ONE_PERSON_STYLE_KEYS:
                href += "?solution=" + duplicated_page_solution_param(page["url"])
            tag = re.sub(r'href="#(?:enquire|enquiry)"', lambda _: 'href="'+href+'"', tag, count=1)
            if external and 'target=' not in tag:
                tag = re.sub(r'^<a\b', '<a target="_blank" rel="noopener noreferrer"', tag, count=1)
            return tag
        body = re.sub(r'<a\b[^>]*href="#(?:enquire|enquiry)"[^>]*>', enquiry_link, body)
        if page["key"] in ONE_PERSON_STYLE_KEYS:
            # Move the existing consultation, retaining its CTA and offer ticket.
            consultation = re.search(r'<section\b(?=[^>]*\bid="consultation")[^>]*>[\s\S]*?</section>', body)
            calculator = re.search(r'<section\b(?=[^>]*\bid="customise")[^>]*>[\s\S]*?</section>', body)
            if not consultation or not calculator:
                raise SystemExit("One-person consultation or calculator missing")
            banner = consultation.group(0)
            body = body.replace(banner, "", 1).replace(calculator.group(0), banner, 1)
            # Match the enquiry section's team-size and workspace fields, while
            # preserving property selection and the existing lead delivery.
            body, changed = re.subn(r'<label for="timeline">Move-in timeline</label><select\b[^>]*id="timeline"[^>]*>[\s\S]*?</select>', '<label for="timeline">Team size</label><select id="timeline" name="teamSize" required><option value=""></option><option>Just me</option><option>2 – 5</option><option>6 – 15</option><option>15+</option></select>', body, count=1)
            if changed != 1:
                raise SystemExit("One-person team size field missing")
            body = body.replace("'Move-in timeline: '", "'Team size: '").replace("timeline:document.getElementById('timeline').value", "teamSize:document.getElementById('timeline').value")
            body = body.replace("document.getElementById('officeEnquiry').addEventListener('submit',function(e){e.preventDefault();", "document.getElementById('officeEnquiry').addEventListener('submit',function(e){e.preventDefault();if(!this.reportValidity())return;")

        # FAQ introductions are informational; retain all other enquiry actions.
        body = remove_faq_actions(body)
        body = standardise_contact_fields(body)
        body = align_enquiry_fields(body, page["key"])
        body = normalize_brand_red(body)
        if page["key"] == "category":
            category_benefit_scripts = [m.group(0) for m in SCRIPT_RE.finditer(body) if re.match(r"\s*/\*!\s*\n\s*\*\s*(GSAP|ScrollTrigger)\s+", m.group(2)) or "const sec=document.getElementById('benefits')" in m.group(2)]
            if len(category_benefit_scripts) != 3:
                raise SystemExit("Expected the three existing managed-office benefit scripts")
        if page["key"] == "workspaces":
            body += """<dialog id="wePropertyDrawer" aria-labelledby="wePropertyDrawerTitle"><div class="we-property-drawer-head"><img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen" width="640" height="85"><button type="button" id="wePropertyDrawerClose" aria-label="Close property description"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button></div><div class="we-property-drawer-body"><span class="we-property-drawer-kicker">THE WORKSPACE</span><h2 id="wePropertyDrawerTitle">About WE 1001<span>.</span></h2><p>Located in Jayanagar 3rd Block, Bangalore, our WE 1001 workspace brings together furnished private offices, coworking spaces and meeting rooms in a professional setting. Whether you work independently or manage a growing team, explore flexible workspace options with everyday office essentials.</p><h3>Find the right setup for your team</h3><p>Our team can help you choose the right setup for your business, from your team size and preferred office layout to move-in requirements and available plans.</p></div></dialog><script>/* we-independent-property-drawer */
(()=>{const trigger=document.getElementById('wePropertyMore'),drawer=document.getElementById('wePropertyDrawer'),closeButton=document.getElementById('wePropertyDrawerClose');if(!trigger||!drawer||!closeButton)return;
let closing=false,previousOverflow='',timer;
const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
function open(){if(drawer.open||closing)return;previousOverflow=document.body.style.overflow;drawer.showModal();document.body.style.overflow='hidden';drawer.querySelector('.we-property-drawer-body').scrollTop=0;closeButton.focus({preventScroll:true});if(reduced()){drawer.classList.add('is-visible');return;}requestAnimationFrame(()=>requestAnimationFrame(()=>{if(drawer.open&&!closing)drawer.classList.add('is-visible')}));}
function close(){if(!drawer.open||closing)return;closing=true;drawer.classList.remove('is-visible');if(reduced()){drawer.close();return;}timer=setTimeout(()=>{if(drawer.open)drawer.close()},300);}
trigger.addEventListener('click',open);closeButton.addEventListener('click',close);
drawer.addEventListener('cancel',e=>{e.preventDefault();close()});
drawer.addEventListener('click',e=>{if(e.target!==drawer)return;const r=drawer.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close()});
drawer.addEventListener('close',()=>{clearTimeout(timer);closing=false;drawer.classList.remove('is-visible');document.body.style.overflow=previousOverflow;trigger.focus({preventScroll:true})});
drawer.dataset.ready='true';
})();</script>"""
        body = extract_scripts(body, page["key"])
        if page["key"] == "home":
            logo = re.search(r'<img src="(/assets/img/workspace-by-emlen-[^"]+)"', body).group(1)
            body = body.replace('src="LOGO"', f'src="{logo}"')
        # head-only inline script (reduced-motion class) is part of the head in the workspaces page
        head_scripts = "".join(f'<script src="{asset("js", page["key"] + "-head", m.group(2).strip() + ";")}"></script>'
                               for m in SCRIPT_RE.finditer(head))
        # Shared font families and all design-system weights, including Light 300.
        font_url = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,600;12..96,700;12..96,800&family=Poppins:wght@300;400;500;600;700&display=swap"
        new_head = make_head(page, metas, css_path, font_url, title) + head_scripts + json_ld(page)
        lang = "en"
        out = f'<!doctype html>\n<html id="we-site" lang="{lang}">\n<head>\n{new_head}\n</head>\n{body_tag}\n{body}</body>\n</html>\n'
        write(page["out"], out)
        print(f"  {page['out']:<52} {len(out)/1024:7.1f} KB  (css {len(css)/1024:.0f} KB)")

    # A directory of independent static policy pages.
    legal_css = "\n".join((SRC / name).read_text(encoding="utf-8") for name in
        ("styles/typography.css",ROOT / "packages/static/buttons/buttons.css",ROOT / "packages/static/cards/cards.css","styles/consistency.css","styles/site-polish.css","pages/legal/legal.css"))
    legal_path = asset("css","legal",normalize_brand_red(legal_css))
    legal_template = (SRC / "pages/legal/master.html").read_text(encoding="utf-8")
    legal_policies = [["privacy-policy","Privacy Policy","https://workspacebyemlen.com/legal/privacy-policy/"],["terms-of-use","Terms of Use","https://workspacebyemlen.com/legal/terms-of-use/"],["payment-policy","Payment & Refund Policy","https://workspacebyemlen.com/legal/payment-policy/"],["house-rules","House Rules","https://workspacebyemlen.com/legal/house-rules/"],["equal-opportunity-statement","Equal Opportunity Statement","https://workspacebyemlen.com/legal/equal-opportunity-statement/"],["meeting-policy","Meeting & Conference Room Policy","https://workspacebyemlen.com/meeting-policy"],["internet-access-tos","Data Connection & Internet Access - ToS","https://workspacebyemlen.com/legal/internet-access-tos/"]]
    chevron = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>'
    def write_legal(url, title, content):
        page = dict(key="legal", url=url)
        body = rep(legal_template,"<!-- LEGAL_PAGE_CONTENT -->",content,label="legal page content")
        body = apply_shared_footer(body,"legal")
        body = extract_scripts(body,"legal")
        head = make_head(page,{"description":title+" | Workspace by Emlen"},legal_path,font_url,title+" | Workspace by Emlen")
        write(url.strip("/")+"/index.html",'<!doctype html><html id="we-site" lang="en"><head>'+head+'</head><body>'+body+'</body></html>')
    # Dedicated enquiry destination; use the existing lead delivery contract (CRM or WhatsApp).
    enquiry_markup = """<div class="legal-intro"><h1>Talk with <span class="red">us.</span></h1><p>Tell us what your business needs and our team will help you find the right workspace.</p></div>
    <section class="we-enquiry-page">"""+DEDICATED_ENQUIRY_FORM+"""
    <aside><h2>Let's find the right workspace for your business</h2><p>Discuss your location, team size and workspace requirements with us.</p><a href="tel:+919814953954">Call +91 98149 53954</a></aside></section>
    <script>(function(){var f=document.getElementById('weDedicatedEnquiry'),status=document.getElementById('weDedicatedEnquiryStatus');var query=new URLSearchParams(location.search);if(query.get('solution')==='day-pass')f.elements.workspaceType.value='Day pass';if(['Bangalore','Birmingham'].includes(query.get('city')))f.elements.location.value=query.get('city');var interest=query.get('interest'),property=query.get('property');if(interest||property)f.elements.requirements.value='Interested in '+[interest,property].filter(Boolean).join(' at ').slice(0,240);var solutions={'managed-office':'Managed office','coworking':'Coworking','meeting':'Meeting and conference rooms','virtual-office':'Virtual office','other':'Other'};if(solutions[query.get('solution')])f.elements.workspaceType.value=solutions[query.get('solution')];f.addEventListener('submit',function(e){e.preventDefault();var button=f.querySelector('button[type=submit]'),payload=Object.assign({source:'dedicated-enquiry'},Object.fromEntries(new FormData(f)));payload.name=[payload.name.trim(),payload.lastName.trim()].filter(Boolean).join(' ');if(!window.EmlenLead){status.hidden=false;status.textContent='Please try again or call our team.';return;}button.disabled=true;EmlenLead.deliver(EmlenLead.format(payload),payload,status).then(function(result){if(result.mode==='api')f.reset();}).catch(function(){}).finally(function(){button.disabled=false;});});})();</script>"""
    dedicated_cards = '<div class="we-enquiry-values">'+''.join(
        '<article class="we-enquiry-value">'+VALUE_PLUS+'<h3 data-we-shared="'+value_key+'_title">'+html.escape(title)
        +'</h3><p data-we-shared="'+value_key+'_copy">'+html.escape(copy)+'</p></article>'
        for title, copy, value_key in founder_values())+'</div>'
    dedicated_metrics = ('<div class="we-dedicated-metrics">'
        '<div><strong data-we-shared="module_experience_stat_seats_value">500+</strong>'
        '<span data-we-shared="module_experience_stat_seats_label">Seats</span></div>'
        '<div><strong data-we-shared="module_experience_stat_years_value">2+</strong>'
        '<span data-we-shared="module_experience_stat_years_label">Years of Experience</span></div>'
        '<div><strong data-we-shared="module_experience_stat_companies_value">109+</strong>'
        '<span data-we-shared="module_experience_stat_companies_label">Companies Assisted</span></div></div>')
    enquiry_markup = rep(enquiry_markup, '<section class="we-enquiry-page">', '<section id="enquiry-form" class="we-enquiry-page we-founder-enquiry-page" aria-label="Workspace enquiry">', label="dedicated enquiry layout")
    enquiry_markup = rep(enquiry_markup, '<aside><h2>Let\'s find the right workspace for your business</h2><p>Discuss your location, team size and workspace requirements with us.</p><a href="tel:+919814953954">Call +91 98149 53954</a></aside>', '<div class="we-dedicated-trust"><h2>A workspace partner for <span class="red">your business growth.</span></h2>'+founder_note()+'<div class="we-quick-chat"><a class="we-dedicated-whatsapp" href="https://wa.me/919814953954" target="_blank" rel="noopener noreferrer" aria-label="Prefer a quick chat? Open WhatsApp in a new tab"><span>Prefer a quick chat?</span>'+"<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M21 11.6a9 9 0 0 1-13.3 7.9L3 21l1.5-4.7A9 9 0 1 1 21 11.6Z\"/><path d=\"M8 7c-2 3 3 8 6 8l2-2-3-1-1 1-2-2 1-1-1-3Z\"/></svg>"+'</a></div></div>', label="founder beside form")
    # Product catalogue: use the exact same inventory as the interactive mega menu.
    catalogue_css = legal_css + "\n" + (SRC / "pages/solutions/solutions-catalogue.css").read_text(encoding="utf-8")
    catalogue_path = asset("css", "solutions", normalize_brand_red(catalogue_css))
    # Minimal catalogue: full product taxonomy and all canonical destinations,
    # presented in the established Emlen gradient/glass category-card language.
    parts = ['<div class="legal-intro we-catalogue-intro">'
             '<h1>Workspace <span class="red">solutions.</span></h1>'
             '<p>Find the right space for the way you work.</p>'
             '</div><div class="catalogue-groups">']
    products = {p["name"]: p for g in SOLUTION_GROUPS for p in g["products"]}
    # Use the existing first-party icon language, not image assets or external icons.
    icon_shapes = {
        "One-Person Office": '<circle cx="12" cy="7" r="3"/><path d="M5 21v-3a7 7 0 0 1 14 0v3Z"/>',
        "Small Team Office": '<circle cx="9" cy="7" r="3"/><path d="M2 20v-2a7 7 0 0 1 14 0v2M17 4a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5v2"/>',
        "Large Team Office": '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><circle cx="12" cy="19" r="2"/><path d="m10 7-3 3m7-3 3 3m0 4-3 3m-4 0-3-3"/>',
        "Full Floor Office": '<path d="M3 3h18v18H3ZM3 12h10V3m0 9h8m-8 0v9M7 12v9"/>',
        "Dedicated Desk": '<rect x="4" y="3" width="12" height="9" rx="1"/><path d="M10 12v4m-4 0h8M2 17h20M4 17v5m16-5v5"/>',
        "Day Pass": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18m-13 6 3 3 5-5"/>',
        "Coworking Access Plans": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8m-8 4h5"/>',
        "Private Offices": '<path d="M3 21h18M6 21V3h12v18M14 12h1"/>',
        "Day Office": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M7 2v4m10-4v4M3 9h18m-9 3v4l3 2"/>',
        "Virtual Office": '<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M8 21h8m-4-4v4m-5-9 5-4 5 4v3H7Z"/>',
        "Meeting Rooms": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 3h4m-4 18h4M3 10v4m18-4v4"/>',
        "Training Rooms": '<rect x="3" y="3" width="18" height="11" rx="1"/><path d="M12 14v4m-4 3 4-3 4 3M7 7h10m-10 3h6"/>',
        "Event Space": '<path d="m3 21 4-13 9 9-13 4ZM14 3v3m7 3-3 1m-1-6 2-2m-7 10 2-3"/>',
        "Managed Offices": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h2m4 0h2M8 11h2m4 0h2M8 15h2m4 0h2M10 21v-3h4v3"/>',
        "Enterprise & GCC": '<path d="M3 21V7h8v14m2 0V3h8v18M6 11h2m-2 4h2m8-8h2m-2 4h2m-2 4h2M2 21h20"/>',
    }
    used = []
    for group_id, group_title, group_href, names in CATALOGUE_GROUPS:
        parts.append('<section class="catalogue-category" id="'+html.escape(group_id,quote=True)+'" aria-labelledby="title-'+group_id+'">'
                     '<div class="catalogue-cards">')
        for name in names:
            product = products[name]
            used.append(name)
            icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icon_shapes[name]+'</svg>'
            parts.append('<a class="catalogue-tile" href="'+html.escape(product["href"],quote=True)+'">'+icon
                         +'<span class="catalogue-tile-content"><span class="catalogue-tile-name">'+html.escape(name)
                         +'</span></span></a>')
        parts.append('</div><div class="catalogue-category-footer"><h2 id="title-'+group_id
                     +'"><a class="catalogue-group-link" href="'+html.escape(group_href,quote=True)
                     +'"><span>'+html.escape(group_title)+'</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13"/></svg></a></h2>'
                     +'</div></section>')
    if sorted(used) != sorted(products):
        raise SystemExit("Catalogue groups must cover each existing product exactly once")
    parts.append('</div><div class="we-catalogue-bottom"><div><span>NOT SURE WHICH SPACE FITS?</span>'
                 '<h2>Tell us what your team needs.</h2><p>We’ll help you explore suitable workspace options and locations.</p></div>'
                 '<a href="/enquiry/">Talk with us <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg></a></div>')
    catalogue_body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", "".join(parts), label="solutions catalogue content")
    catalogue_body = rep(catalogue_body, 'class="legal-main"', 'id="workspace-solutions-catalogue" class="legal-main we-catalogue"', label="catalogue layout")
    catalogue_body = apply_shared_footer(catalogue_body, "legal")
    catalogue_body = extract_scripts(catalogue_body, "solutions")
    catalogue_head = make_head(dict(key="solutions",url="/solutions/"), {"description":"Explore managed offices, private offices, coworking, meeting rooms and additional workspace solutions."}, catalogue_path, font_url, "Workspace Solutions | Workspace by Emlen")
    write("solutions/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+catalogue_head+'</head><body>'+catalogue_body+'</body></html>')
    # Location directory: reuse the actual built homepage cards, including their
    # fingerprinted photos and approved property codes. Never invent a new property.
    home_markup = (OUT / "index.html").read_text(encoding="utf-8")
    location_cards = {}
    property_pages_data = []
    property_routes = {"location-jayanagar": "/workspaces/", "location-jp-nagar": "/properties/jp-nagar/", "location-bannerghatta-road": "/properties/bannerghatta-road/", "location-arekere": "/properties/arekere/", "location-birmingham": "/properties/birmingham/"}
    property_names = {"location-jayanagar": "Workspace by Emlen — Jayanagar", "location-jp-nagar": "Workspace by Emlen — JP Nagar", "location-bannerghatta-road": "Workspace by Emlen — Bannerghatta Road", "location-arekere": "Workspace by Emlen — Arekere", "location-birmingham": "Workspace by Emlen — Birmingham"}
    category_labels = dict(DIRECTORY_CATEGORIES)
    # Directory listing chips: canonical service order without Enterprise & GCC.
    # Only Jayanagar's categories are confirmed. Other cards show enquiry options,
    # not a promise of onsite availability, and remain excluded from solution-filter matches.
    listing_options = ("virtual-office", "coworking-solutions", "day-pass",
                       "managed-office", "meeting-room", "private-office")
    def enrich_location_card(card, code, locality, categories, is_confirmed):
        """Use the same image, code, title, service-chip and CTA layout on every
        property while distinguishing confirmed Jayanagar offerings from
        general options that require availability confirmation elsewhere."""
        # Property ID is the primary listing heading; locality is the supporting label.
        card = re.sub(r'<h3>[^<]*</h3>', lambda _: '<h3 class="lk-property-id">'+html.escape(code)+'</h3><p class="lk-property-name">'+html.escape(locality.replace("Workspace by Emlen — ", ""))+'</p>', card, count=1)
        chips = ''.join('<li>'+html.escape(category_labels[key])+'</li>' for key in categories)
        # Avoid repeated explanatory text on every card; service chips remain.
        lead = ''
        card = re.sub(r'(<p class="lk-a">[\s\S]*?</p>)',
                      lambda m: m.group(1)+lead+'<ul class="lk-tags">'+chips+'</ul>', card, count=1)
        return card.replace('<span>Explore this workspace</span>', '<span>View details</span>', 1)
    property_codes = {"location-jayanagar": "WE 1001", "location-jp-nagar": "WE 1002", "location-bannerghatta-road": "WE 1003", "location-arekere": "WE 1004", "location-birmingham": "WE - 1111"}
    for location_id in ("location-jayanagar","location-jp-nagar","location-bannerghatta-road","location-arekere","location-birmingham"):
        pattern = r'<article\b(?=[^>]*\bid="' + location_id + r'")[^>]*>[\s\S]*?</article>'
        matches = re.findall(pattern, home_markup)
        if len(matches) != 1:
            raise SystemExit("Location card missing or duplicated: " + location_id)
        card = matches[0]
        # Temporary shared destination, per client request.
        if card.count('<a class="lk-c" href="/workspaces/">') != 1:
            raise SystemExit("Location action marker changed: " + location_id)
        is_confirmed = location_id == "location-jayanagar"
        confirmed = listing_options if is_confirmed else ()
        if is_confirmed:
            card = card.replace('<article class="lk"', '<article class="lk" data-solutions="'+' '.join(confirmed)+'"', 1)
        card = enrich_location_card(card, property_codes[location_id],
                                    property_names[location_id], listing_options, is_confirmed)
        if location_id == "location-birmingham":
            # Use an explicitly illustrative office interior only on listing cards.
            # Do not represent this asset as a verified Birmingham property photo.
            card = re.sub(
                r'<div class="lc-photo-placeholder"[^>]*>[\s\S]*?</div>',
                '<div class="lk-image-frame lk-image-frame--illustrative"><img src="/assets/img/illustrative-bright-private-office-interior-for--290e236b.jpg" alt="Illustrative furnished office interior, not a photograph of the Birmingham property" loading="lazy"><span class="lk-image-caption">Illustrative image</span></div>',
                card, count=1
            )
        location_cards[location_id] = card.replace('href="/workspaces/"', 'href="'+property_routes[location_id]+'"', 1)
        # Change the corresponding homepage card without touching its navigation or gallery.
        home_markup = home_markup.replace(matches[0], matches[0].replace('href="/workspaces/"', 'href="'+property_routes[location_id]+'"', 1), 1)
        if location_id != "location-jayanagar":
            title = property_names[location_id]
            city = "Birmingham" if location_id == "location-birmingham" else "Bangalore"
            address = re.search(r'<p class="lk-a">([\s\S]*?)</p>', card)
            media = re.search(r'<img\b[^>]*\bsrc="([^"]+)"', card)
            property_pages_data.append({
                "location_id": location_id, "name": title, "code": property_codes[location_id],
                "address": (address.group(1) if address else html.escape(city)),
                "image": (None if location_id == "location-birmingham" else media.group(1) if media else None), "url": property_routes[location_id],
            })
    write("index.html", home_markup)
    # Compose the enquiry page from the existing home clientele, trust cards,
    # property photos and FAQ content. All sections share the existing design tokens.
    clientele_match = re.search(r'<div class="cl" aria-label="Clientele">[\s\S]*?</ul></div>', home_markup)
    if not clientele_match:
        raise SystemExit("Homepage clientele missing")
    enquiry_markup += '<section id="enquiry-clientele" class="we-enquiry-block" aria-label="Clientele">'+clientele_match.group(0)+'</section>'
    enquiry_markup += '<section id="enquiry-about" class="we-enquiry-block" aria-labelledby="enquiry-about-title"><h2 id="enquiry-about-title">About Workspace <span class="red">by Emlen.</span></h2><p>Workspace solutions built around your business needs. Explore furnished private offices, coworking, meeting rooms, virtual offices and flexible workspace options.</p>'+dedicated_cards+dedicated_metrics+'</section>'
    enquiry_markup += '<section id="locations" class="lc we-enquiry-block" aria-labelledby="enquiry-location-title"><div class="we-enquiry-section-heading"><div><h2 id="enquiry-location-title">Find a workspace near you.</h2><p>Explore our flexible workspace locations and find the right space for your business.</p></div><a class="legal-back" href="/locations/">Explore all locations '+chevron+'</a></div><div class="we-location-grid">'+''.join(location_cards.values())+'</div></section>'
    import ast
    raw_property = (SRC / "pages/workspaces/master.html").read_text(encoding="utf-8")
    faq_source = re.search(r'const faqs=([\s\S]*?);\s*const faqList=', raw_property)
    if not faq_source:
        raise SystemExit("Existing workspace FAQ source missing")
    faq_items = ast.literal_eval(faq_source.group(1))
    faq_items = [(q, "Explore our featured locations in Bangalore and Birmingham. Ask our team about exact addresses and current availability." if q == "Which locations can I choose from?" else answer) for q, answer in faq_items]
    enquiry_markup += '<section id="faqs" class="we-enquiry-block we-enquiry-faq" aria-labelledby="enquiry-faq-title"><div><h2 id="enquiry-faq-title">Before you <span class="red">decide.</span></h2><p>Answers to the practical questions that matter when choosing your next workspace.</p></div><div class="legal-accordions">'+''.join('<details class="we-policy-section"><summary>'+html.escape(q)+'</summary><div class="we-policy-body"><p>'+html.escape(answer)+'</p></div></details>' for q, answer in faq_items)+'</div></section>'
    enquiry_body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", enquiry_markup, label="dedicated enquiry content")
    enquiry_body = rep(enquiry_body, 'class="legal-main"', 'id="we-enquiry-main" class="legal-main"', label="enquiry layout")
    enquiry_body = apply_shared_footer(enquiry_body, "legal")
    enquiry_body = standardise_contact_fields(enquiry_body)
    enquiry_body = enquiry_body.replace("</body>", """<script>(function(){var a=document.querySelector(".we-dedicated-whatsapp");if(!a)return;var timer;function reset(){a.classList.remove("is-opening");}a.addEventListener("click",function(){a.classList.add("is-opening");clearTimeout(timer);timer=setTimeout(reset,550);});window.addEventListener("pageshow",reset);})();</script></body>""")
    enquiry_body = extract_scripts(enquiry_body, "enquiry")
    def embedded_location_card_fix(scope):
        """The location directory's horizontal 36/64 split card (see
        locations-directory.css) is sized for its own wide single-column
        results list. Reused at the narrower 3-up grid on the enquiry page
        and solution pages, its <img> has no explicit width, so as a
        replaced element it renders at its own intrinsic size instead of
        filling its 36% column -- it spills across the card, overlapping
        the heading and button. Override back to the proven vertical
        home-carousel card shape there, keeping the code pill and tags."""
        return (
            "html#we-site body "+scope+" .lk{display:flex;flex-direction:column;grid-template-columns:none}"
            "html#we-site body "+scope+" .lk>img,html#we-site body "+scope+" .lk>.lc-photo-placeholder{width:100%;height:auto;aspect-ratio:1.47;max-height:none;min-height:0}"
            "html#we-site body "+scope+" .lk-g{padding:14px 10px 10px}"
            "html#we-site body "+scope.rsplit(' ', 1)[0]+" .we-location-grid{align-items:start}"
        )
    enquiry_css = legal_css + "\n" + (SRC / "pages/home/location-discovery.css").read_text(encoding="utf-8") + "\n" + (SRC / "pages/locations/locations-directory.css").read_text(encoding="utf-8").replace("#workspace-locations-directory", "#we-enquiry-main")
    enquiry_css += "\n" + embedded_location_card_fix("#we-enquiry-main #locations.lc")
    # Reuse the exact logo sprite rules, scoped to the enquiry clientele.
    enquiry_css += "\n" + "\n".join(line.replace(".hero .cl-logo", "#enquiry-clientele .cl-logo") for line in (SRC / "pages/home/photo-solutions.css").read_text(encoding="utf-8").splitlines() if ".cl-logo-grid" in line or ".cl-logo-cell" in line)
    enquiry_css += "\n" + (ROOT / "packages/static/forms/forms.css").read_text(encoding="utf-8") + "\n" + (SRC / "pages/enquiry/enquiry-page.css").read_text(encoding="utf-8")
    enquiry_path = asset("css", "enquiry", normalize_brand_red(enquiry_css))
    enquiry_head = make_head(dict(key="enquiry",url="/enquiry/"), {"description":"Enquire about Workspace by Emlen offices, coworking and meeting rooms in Bangalore and Birmingham."}, enquiry_path, font_url, "Talk with us | Workspace by Emlen")
    write("enquiry/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+enquiry_head+'</head><body>'+enquiry_body+'</body></html>')
    location_parts = [
        '<div class="legal-intro"><h1>Find a workspace <span class="red">near you.</span></h1><p>Explore our locations across Bangalore and Birmingham and find the right workspace for your team.</p></div>' ,
        '<section id="locations" class="lc" aria-label="All workspace locations"><div class="we-location-filters" role="group" aria-label="Filter workspace locations"><div class="lc-picker"><span>Country</span><select id="directoryCountry" aria-label="Filter by country"><option value="">All countries</option><option value="india">India</option><option value="uk">United Kingdom</option></select></div><div class="lc-picker"><span>City</span><select id="directoryLocation" aria-label="Filter by city" disabled><option value="">Select country first</option></select></div><div class="lc-picker"><span>Solution category</span><select id="directorySolution" aria-label="Filter by solution category">'+directory_solution_options()+'</select></div></div><div class="we-location-results-layout"><div class="we-location-results"><p class="we-location-empty" id="directoryEmpty" role="status" hidden>No confirmed locations match this selection. <a href="/enquiry/">Ask our team about availability.</a></p>'
    ]
    for country_id, country, city_id, city, ids in (
        ("india","India","bangalore","Bangalore",("location-jayanagar","location-jp-nagar","location-bannerghatta-road","location-arekere")),
        ("uk","United Kingdom","birmingham","Birmingham",("location-birmingham",)),
    ):
        location_parts.append('<section class="we-location-country" data-country="'+country_id+'" aria-label="'+city+', '+country+'"><div class="we-location-city" id="'+city_id+'"><div class="we-location-grid">'+''.join(location_cards[i] for i in ids)+'</div></div></section>')
    location_parts.append('</div><aside class="we-location-help we-location-help--gradient" aria-labelledby="we-location-help-title"><h2 id="we-location-help-title">Didn’t find your location?</h2><div class="we-location-help-glass"><p>We can build a <strong>fully furnished office</strong> for your team at your desired location, ready in <strong>as little as 3 months.</strong></p></div><button class="we-location-help-cta" id="weBrochureOpen" type="button" aria-haspopup="dialog">Talk to us '+chevron+'</button></aside></div></section>'+location_help_dialog()+'<script>/* we-independent-location-directory */\n'+ (SRC / "pages/locations/locations-directory.js").read_text(encoding="utf-8") + '</script>'+
        '<script>/* we-independent-consultation */\n'+ (SRC / "pages/locations/locations-dialog-fallback.js").read_text(encoding="utf-8") + '</script>')
    location_body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", "".join(location_parts), label="location directory content")
    location_body = rep(location_body, 'class="legal-main"', 'id="workspace-locations-directory" class="legal-main"', label="location directory layout")
    location_body = apply_shared_footer(location_body, "legal")
    location_body = extract_scripts(location_body, "locations")
    location_css = legal_css + "\n" + (SRC / "pages/home/location-discovery.css").read_text(encoding="utf-8") + "\n" + (SRC / "pages/locations/locations-directory.css").read_text(encoding="utf-8")
    location_css += "\n" + (ROOT / "packages/static/forms/forms.css").read_text(encoding="utf-8") + "\n" + (ROOT / "packages/static/dialogs/brochure-dialog.css").read_text(encoding="utf-8")
    location_path = asset("css", "locations", location_css)
    location_head = make_head(dict(key="locations",url="/locations/"), {"description":"Browse Workspace by Emlen locations in Bangalore and Birmingham."}, location_path, font_url, "All Locations | Workspace by Emlen")
    write("locations/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+location_head+'</head><body>'+location_body+'</body></html>')
    # City landing pages share the original service catalogue, location inventory,
    # enquiry form and legal-shell navigation/footer. No second property database.
    from site_builder.pages.city import BANGALORE, compose_city
    city_markup = compose_city(BANGALORE, products, location_cards, raw_property,
                               home_markup, enquiry_markup, dedicated_cards,
                               dedicated_metrics, founder_note())
    city_body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", city_markup, label="city page content")
    city_body = rep(city_body, 'class="legal-main"', 'id="we-city-main" class="legal-main"', label="city page layout")
    city_body = standardise_contact_fields(apply_shared_footer(city_body, "legal"))
    city_body = extract_scripts(remove_faq_actions(city_body) + brochure_dialog("city-brochure"), "city-bangalore")
    brochure_styles = (SRC / "pages/home/photo-solutions.css").read_text(encoding="utf-8").split("/* Homepage brochure:", 1)[1].split("/* Compact editorial download banner:", 1)[0]
    # Apply the actual approved shared component CSS, not city-only lookalikes.
    city_clientele_css = "\n".join(line.replace(".hero .cl-logo", "#city-clientele .cl-logo") for line in (SRC / "pages/home/photo-solutions.css").read_text(encoding="utf-8").splitlines() if ".cl-logo-grid" in line or ".cl-logo-cell" in line)
    from site_builder.pages.country import component_styles
    city_office_css = component_styles(category_benefits_css, r'#offices\b[^{}]*\.office-(?:tile|glass|arrow|special)|\.we-office-shine').replace("#offices", "#city-services")
    city_stories_css = component_styles(home_landing_css, r'(?<![\w-])\.(?:tm|tq)(?![\w-])|\.tm-|\.tq-|#stories\b', r'\btmr\b')
    city_css = legal_css + "\n" + "\n".join((SRC / name).read_text(encoding="utf-8") for name in (ROOT / "packages/static/sections/sections.css",ROOT / "packages/static/forms/forms.css",ROOT / "packages/static/cards/quadrant-highlights.css")) + "\n/* Homepage brochure:" + brochure_styles + "\n" + city_clientele_css + "\n" + city_office_css + "\n" + city_stories_css + "\n" + (SRC / "pages/city/city-page.css").read_text(encoding="utf-8") + "\n" + (ROOT / "packages/static/dialogs/brochure-dialog.css").read_text(encoding="utf-8")
    shared_enquiry_css = (SRC / "styles/site-polish.css").read_text(encoding="utf-8").split("/* Shared home enquiry design", 1)[1]
    shared_enquiry_css = "/* Shared home enquiry design"+shared_enquiry_css
    city_css += "\n"+shared_enquiry_css
    city_css_path = asset("css", "city-bangalore", city_css)
    city_head = make_head(dict(key="city-bangalore",url="/locations/bangalore/"), {"description":"Explore managed offices, private offices, coworking and meeting rooms in Bangalore. Find Workspace by Emlen locations in Jayanagar, JP Nagar, Bannerghatta Road and Arekere."}, city_css_path, font_url, "Office Space & Coworking in Bangalore | Workspace by Emlen")
    write("locations/bangalore/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+city_head+'</head><body>'+city_body+'</body></html>')
    # Dedicated solution landing pages. Each reuses the exact approved
    # property-detail hero, quadrant highlights, enquiry value cards, the real
    # location directory and the homepage testimonials -- no new illustrations,
    # no invented claims. See packages/site_builder/pages/solution.py.
    from site_builder.pages.solution import SOLUTIONS, compose_solution
    # The locations section now reuses One-Person Office's own real card
    # markup/id (#locations .location-card.choose-location), so it already
    # gets its pill glass, shine sweep and arrow styling for free from the
    # shared site-polish/consistency/cards/matched-card-corners rules loaded
    # in legal_css above. Only the base grid/card layout and the "other
    # location" CTA card need new CSS -- neither exists in any shared file,
    # both live only in One-Person Office's own embedded styles.
    solution_locations_css = (SRC / "pages/solution/locations-section.css").read_text(encoding="utf-8")
    solution_css = (legal_css + "\n" + "\n".join((SRC / name).read_text(encoding="utf-8") for name in (
            ROOT / "packages/static/forms/forms.css", ROOT / "packages/static/cards/quadrant-highlights.css",
            "pages/city/city-page.css"))
        + "\n" + solution_locations_css
        + "\n" + city_stories_css
        + "\n" + (SRC / "pages/solution/solution-page.css").read_text(encoding="utf-8")
        + "\n" + (ROOT / "packages/design-system/tokens.css").read_text(encoding="utf-8")
        + "\n" + (SRC / "pages/solution/rich-sections.css").read_text(encoding="utf-8")
        + "\n" + (SRC / "pages/solution/rich-hero.css").read_text(encoding="utf-8"))
    solution_css_path = asset("css", "solution", normalize_brand_red(solution_css))
    # Build all canonical solution pages from the existing reusable section
    # composer: the approved hero, quadrant highlights, location cards,
    # enquiry form and testimonials. The One-Person Office retains its
    # independently approved bespoke master, while every other named
    # solution gets a real stable URL rather than an anchor or broken link.
    for data in SOLUTIONS:
        if data["key"] in ONE_PERSON_STYLE_KEYS:
            # This solution now ships from its own dedicated master.html
            # (see source/data/pages.json), mirroring One-Person Office's
            # bespoke build. Its SOLUTIONS entry stays only as the shared
            # data source for cross-sell tiles and the CMS catalogue key.
            continue
        markup = compose_solution(data, products, location_cards, home_markup,
            enquiry_markup=enquiry_markup, values=dedicated_cards, metrics=dedicated_metrics, founder=founder_note())
        body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", markup, label=data["key"]+" content")
        body = rep(body, 'class="legal-main"', 'id="we-solution-main" class="legal-main we-solution-page"', label=data["key"]+" layout")
        body = apply_shared_footer(body, "solution")
        body = standardise_contact_fields(body)
        body = remove_faq_actions(body)
        body = extract_scripts(body, "solution-"+data["key"])
        description = data["intro"][:155]
        head = make_head(dict(key="solution-"+data["key"], url=data["url"]), {"description": description},
                          solution_css_path, font_url, data["headline"]+" | Workspace by Emlen")
        write(data["url"].strip("/")+"/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+head+'</head><body>'+body+'</body></html>')
    # Category landing pages: an overview above a family of solution pages.
    # Only Coworking needs a new route -- see packages/site_builder/pages/category.py.
    from site_builder.pages.category import CATEGORIES, compose_category
    category_css = (city_css + "\n" + solution_locations_css
        + "\n" + (ROOT / "packages/design-system/tokens.css").read_text(encoding="utf-8")
        + "\n" + (SRC / "pages/solution/rich-sections.css").read_text(encoding="utf-8")
        + "\n" + (SRC / "pages/solution/rich-hero.css").read_text(encoding="utf-8"))
    category_css_path = asset("css", "category", normalize_brand_red(category_css))
    for data in CATEGORIES:
        markup = compose_category(data, products, location_cards, home_markup,
            enquiry_markup=enquiry_markup, values=dedicated_cards, metrics=dedicated_metrics, founder=founder_note())
        body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", markup, label=data["key"]+" category content")
        body = rep(body, 'class="legal-main"', 'id="we-city-main" class="legal-main we-category-page"', label=data["key"]+" category layout")
        body = apply_shared_footer(body, "category")
        body = standardise_contact_fields(body)
        body = remove_faq_actions(body)
        body = extract_scripts(body, "category-"+data["key"])
        description = data["intro"][:155]
        head = make_head(dict(key="category-"+data["key"], url=data["url"]), {"description": description},
                          category_css_path, font_url, data["name"]+" Spaces | Workspace by Emlen")
        write(data["url"].strip("/")+"/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+head+'</head><body>'+body+'</body></html>')
    # Property (single-location) pages: the same property-detail hero already
    # approved for Jayanagar/the old stubs, plus the location directory,
    # founder-note enquiry form and testimonials already shipping on every
    # solution and category page. Reuses solution_css as-is (same wrapper id,
    # we-solution-main, the CSS is already scoped to) -- see property.py.
    from site_builder.pages.property import compose_property
    for data in property_pages_data:
        markup = compose_property(data, location_cards, home_markup,
            enquiry_markup=enquiry_markup, values=dedicated_cards, metrics=dedicated_metrics, founder=founder_note())
        body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", markup, label=data["location_id"]+" property content")
        body = rep(body, 'class="legal-main"', 'id="we-solution-main" class="legal-main we-solution-page"', label=data["location_id"]+" property layout")
        body = apply_shared_footer(body, "property")
        body = standardise_contact_fields(body)
        body = remove_faq_actions(body)
        body = extract_scripts(body, "property-"+data["location_id"])
        description = data["name"]+" workspace by Emlen: "+data["address"]
        head = make_head(dict(key="property-"+data["location_id"], url=data["url"]), {"description": description[:155]},
                          solution_css_path, font_url, data["name"]+" Workspace | Workspace by Emlen")
        write(data["url"].strip("/")+"/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+head+'</head><body>'+body+'</body></html>')
    # Country -> city -> property hierarchy. Both countries use the same landing
    # section functions and the original compiled managed-office benefits.
    from site_builder.pages.country import COUNTRIES, compose_country, benefit_styles
    category_markup = (OUT / "managed-office/south-bangalore/index.html").read_text(encoding="utf-8")
    country_css = city_css + "\n" + benefit_styles(category_benefits_css) + "\n" + (SRC / "pages/country/country-page.css").read_text(encoding="utf-8") + "\n" + shared_enquiry_css
    country_css_path = asset("css", "country-landing", normalize_brand_red(country_css))
    for country in COUNTRIES:
        key = "country-" + country["slug"]
        url = "/locations/" + country["slug"] + "/"
        markup = compose_country(country, products, location_cards, home_markup, enquiry_markup,
                                 dedicated_cards, dedicated_metrics, founder_note(), category_markup)
        body = rep(legal_template, "<!-- LEGAL_PAGE_CONTENT -->", markup + "\n".join(category_benefit_scripts), label=key+" content")
        body = rep(body, 'class="legal-main"', 'id="we-city-main" class="legal-main we-country-main"', label=key+" layout")
        body = standardise_contact_fields(apply_shared_footer(body,"legal"))
        body = extract_scripts(remove_faq_actions(body) + brochure_dialog(key+"-brochure"),key)
        country_name = country["name"].removeprefix("the ")
        title = "Office Space & Coworking in " + country_name + " | Workspace by Emlen"
        head = make_head(dict(key=key,url=url), {"description":country["description"]}, country_css_path, font_url, title)
        if country["slug"] == "united-kingdom":
            head = head.replace('content="en_IN"', 'content="en_GB"')
        write(url.strip("/")+"/index.html", '<!doctype html><html id="we-site" lang="en"><head>'+head+'</head><body>'+body+'</body></html>')
    policy_descriptions = {
        "privacy-policy": "Understand how we collect, use and protect your personal information.",
        "terms-of-use": "Read the terms that govern the use of our websites and services.",
        "payment-policy": "Find information about payments, invoices, taxes and refunds.",
        "house-rules": "Understand the rules for using our offices and shared workspace facilities.",
        "equal-opportunity-statement": "Read our published equal opportunity statement.",
        "meeting-policy": "Review the booking and use of meeting and conference rooms.",
        "internet-access-tos": "Understand the terms for connecting to our workspace data network.",
    }
    policy_icons = {
        "privacy-policy": '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v2"/>',
        "terms-of-use": '<path d="M6 3h9l4 4v14H6zM15 3v5h4M9 12h7m-7 4h7"/>',
        "payment-policy": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/>',
        "house-rules": '<path d="m3 10 9-7 9 7M5 9v12h14V9M9 21v-7h6v7"/>',
        "equal-opportunity-statement": '<path d="M12 3v17M5 21h14M4 7h16M6 7l-4 8h8L6 7Zm12 0-4 8h8l-4-8Z"/>',
        "meeting-policy": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 21l4-5 4 5M7 9h10m-10 3h6"/>',
        "internet-access-tos": '<path d="M3 8a15 15 0 0 1 18 0M6 12a10 10 0 0 1 12 0m-9 4a5 5 0 0 1 6 0"/><circle cx="12" cy="20" r="1"/>',
    }
    directory = '<div class="legal-intro"><h1>Terms &amp; <span class="red">Policies</span></h1><p>Find the information you need about using our workspaces, services and facilities.</p></div><nav class="legal-directory" aria-label="Legal policies">'
    for slug,label,source in legal_policies:
        if slug == "equal-opportunity-statement":
            continue  # Keep the policy route, but omit its directory card.
        icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+policy_icons[slug]+'</svg>'
        directory += '<a class="we-legal-tile" href="/legal/'+slug+'/"><span class="we-legal-tile-icon">'+icon+'</span><div class="we-legal-tile-copy"><strong>'+html.escape(label)+'</strong><span>'+html.escape(policy_descriptions[slug])+'</span></div><span class="we-legal-arrow">'+chevron+'</span></a>'
    directory += '</nav>'
    write_legal("/legal/","Terms & Policies",directory)
    for slug,label,source in legal_policies:
        page_title = "Data Connection & Internet Access - Terms of Service" if slug == "internet-access-tos" else label
        content = '<div class="legal-intro we-policy-intro"><a class="legal-back" href="/legal/"><svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m7-7-7 7 7 7"/></svg><span>All policies</span></a><h1>'+html.escape(page_title)+'</h1><p>'+html.escape(policy_descriptions[slug])+'</p></div><article class="legal-article we-policy-article">'
        policy_file = SRC / ("pages/legal/legal-"+slug+".html")
        def policy_card(heading, section_body):
            return '<details class="we-policy-section"><summary>'+heading+'</summary><div class="we-policy-body">'+section_body+'</div></details>'
        if slug != "equal-opportunity-statement":
            policy = policy_file.read_text(encoding="utf-8")
            sections = re.split(r'(<h2(?:\s[^>]*)?>[\s\S]*?</h2>)', policy, flags=re.I)
            if sections[0].strip():
                if slug == "meeting-policy":
                    content += policy_card("Meeting and conference room rules", sections[0])
                else:
                    content += '<div class="we-policy-preamble">'+sections[0]+'</div>'
            for i in range(1, len(sections), 2):
                heading, section_body = sections[i], sections[i+1]
                content += policy_card(re.sub(r'</?h2[^>]*>', '', heading, flags=re.I), section_body)
        else:
            content += '<p>The full published policy is available on the original Workspace by Emlen website.</p><p><a class="legal-source-link" href="'+html.escape(source,quote=True)+'">Read the published policy '+chevron+'</a></p>'
        write_legal("/legal/"+slug+"/",page_title,content+"</article>")
    # Publish the standalone Emlen legal package without modifying Workspace policies.
    # Its top-level HTML files remain the single editable source of truth.
    for filename in ("index.html", "privacy-policy.html", "terms-of-use.html", "payment-policy.html", "house-rules.html", "meeting-policy.html", "internet-access-tos.html", "equal-opportunity-statement.html"):
        policy = (SRC / "pages/legal/reference" / filename).read_text(encoding="utf-8")
        policy = rep(policy, "</head>", f'<meta name="robots" content="{ROBOTS_POLICY}"></head>', label="Emlen legal robots metadata")
        write("emlen-legal/" + filename, policy)
    htaccess = ROOT / "deploy" / ".htaccess"
    if htaccess.exists():
        write(".htaccess", htaccess.read_bytes())
    make_icons(); make_og()
    make_property_brochure()
    make_workspace_brochure()
    write("site.webmanifest", json.dumps({
        "name": "Workspace by Emlen", "short_name": "Emlen", "start_url": "/", "display": "browser",
        "background_color": "#ffffff", "theme_color": BRAND_RED,
        "icons": [{"src": "/assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2))
    # Do not publish a sitemap for a site intentionally excluded from indexes.
    # Allow crawling so existing indexed URLs can be fetched and deindexed.
    # Request that standards-compliant crawlers do not fetch any page.
    # Keep page-level noindex and X-Robots-Tag as defense in depth for
    # requests that still reach the server; robots.txt is not access control.
    write("robots.txt", "User-agent: *\nDisallow: /\n")
    # Root-owned Contabo release script still requires a sitemap.xml HTTP 200
    # and a reference to this hostname. Keep a compatibility file with ZERO
    # <url> or <loc> entries; robots.txt never advertises it.
    write("sitemap.xml", (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<!-- {SITE_URL} is intentionally noindex/nofollow; this sitemap lists no URLs. -->\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>\n'
    ))
    print(f"  {len(IMG_NAMES)} unique media files extracted")

if __name__ == "__main__":
    main()
