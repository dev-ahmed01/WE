"""home page template — top-to-bottom section composition.

Each element lives in its own file, named by function (home_base.py holds the
shared tokens/helpers). The nav/header and footer come from the shared chrome
(_shared/chrome_functions). TEMPLATE lists the element files per section in
render order; page_template() imports each and resolves its design record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_chrome = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), '_shared', 'chrome_functions')
sys.path.insert(0, _chrome)
from chrome_template import FULL_NAV, MINIMAL_HEADER, FOOTER  # noqa: E402  (shared chrome)

PAGE = "home"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "nav": FULL_NAV,
    "amenity": [
        "home_page_amenity_pill"
    ],  # + 1 state file(s)
    "clientele": [
        "home_page_clientele_logo"
    ],  # + 1 state file(s)
    "findfit": [
        "home_page_findfit_card"
    ],  # + 1 state file(s)
    "hero": [
        "home_page_hero_heading",
        "home_page_hero_heading_accent",
        "home_page_hero_subtitle",
        "home_page_hero_wordmask"
    ],
    "section": [
        "home_page_section_heading"
    ],
    "stories": [
        "home_page_stories_quote"
    ],
    "footer": FOOTER,
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    out = []
    for section, names in TEMPLATE.items():
        out.append((section, [getattr(importlib.import_module(n), n)() for n in names]))
    return out


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:16} {len(records)} element(s)")
