"""city page template — top-to-bottom section composition.

Each element lives in its own file, named by function (city_base.py holds the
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

PAGE = "city"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "brochure": [
        "city_page_brochure_button"
    ],  # + 1 state file(s)
    "category": [
        "city_page_category_card"
    ],  # + 1 state file(s)
    "hero": [
        "city_page_hero_collage_image",
        "city_page_hero_cta",
        "city_page_hero_heading",
        "city_page_hero_intro"
    ],  # + 1 state file(s)
    "location": [
        "city_page_location_card"
    ],  # + 1 state file(s)
    "testimonial": [
        "city_page_testimonial_card"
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
