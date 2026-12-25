"""SEO generation: <head> composition (meta tags, Open Graph, canonical,
robots, icons, fonts, vendor script tags) and per-page JSON-LD.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Logic is unchanged byte-for-byte; only location moved.
"""
import html, json

from .paths import ROOT, SRC, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER
from .config import SITE_URL, PHONE_TEL, ROBOTS_POLICY, HOME_DESCRIPTION
from .assets import asset, sha, normalize_brand_red
from .navigation import NAV_SCRIPT, NAV_STYLE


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
    footer_css = (ROOT / "do-not-touch/source/static/footer/footer.css").read_text(encoding="utf-8") + (ROOT / "do-not-touch/source/static/footer/icons.css").read_text(encoding="utf-8")
    parts.append('<link rel="stylesheet" href="'+asset("css", "site-footer", footer_css)+'">')
    parts.append('<link rel="stylesheet" href="'+asset("css","matched-card-corners",(ROOT / "do-not-touch/source/static/cards/matched-card-corners.css").read_text(encoding="utf-8"))+'">')
    parts.append(f'<link rel="stylesheet" href="/assets/css/site-navigation.{sha(normalize_brand_red(NAV_STYLE))}.css">')
    parts.append('<script src="/assets/js/config.js"></script>')
    parts.append('<script src="/assets/js/site.js" defer></script>')
    parts.append('<script src="'+asset("js", "we-cms-live", (OTHER / "runtime/live-publication.js").read_text(encoding="utf-8"))+'" defer></script>')
    parts.append('<script src="'+asset("js", "we-cms-shared-modules", (OTHER / "runtime/live-shared-modules.js").read_text(encoding="utf-8"))+'" defer></script>')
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
