"""Navigation generation: mega-menu category data and the fingerprint-ready
navigation.js / navigation.css shared assets.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Logic is unchanged byte-for-byte; only location moved.
"""
import html, json

from .paths import ROOT, SRC, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER

SOLUTION_GROUPS = json.loads((DB / "solutions.json").read_text(encoding="utf-8"))
CATALOGUE_GROUPS = json.loads((DB / "navigation.json").read_text(encoding="utf-8"))['catalogue_groups']
HOME_SOLUTION_GROUPS = json.loads((DB / "navigation.json").read_text(encoding="utf-8"))['home_solution_groups']
# The nav mega-menu lists every workspace category (so admin-pushed pages in any
# of them have somewhere to appear), independently of which ones the homepage
# tile matrix (home_photo_solutions, below) currently shows.
NAV_CATEGORY_GROUPS = json.loads((DB / "navigation.json").read_text(encoding="utf-8"))['nav_category_groups']

DIRECTORY_CATEGORIES = json.loads((DB / "navigation.json").read_text(encoding="utf-8"))['directory_categories']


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
            # Managed Offices is a category landing page, not an individual
            # solution detail. Its destination belongs in the category column.
            if group_id == "managed-office" and product == "Managed Offices":
                continue
            links.append({"name": name, "href": products[product]["href"]})
        groups.append({"id": group_id, "title": title, "products": links,
                       "href": "/categories/managed-office/" if group_id == "managed-office" else None})
    return groups


NAV_SCRIPT = (ROOT / "do-not-touch/source/static/navigation/navigation.js").read_text(encoding="utf-8").replace("/* SOLUTION_CATALOGUE */ []", json.dumps(navigation_solution_groups(), ensure_ascii=False))
NAV_STYLE = (ROOT / "do-not-touch/source/static/navigation/navigation.css").read_text(encoding="utf-8")
