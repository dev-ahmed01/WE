"""city page template — top-to-bottom section composition.

Each page element lives in its own file (city_base.py holds shared tokens and
helpers). The nav/header and footer come from the shared chrome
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
        "city_page_brochure_button_01_Red"
    ],  # + 1 state variant file(s)
    "category": [
        "city_page_category_card_01_ManagedOffice",
        "city_page_category_card_02_Coworking",
        "city_page_category_card_03_MeetingRoom",
        "city_page_category_card_04_VirtualOffice",
        "city_page_category_card_05_HoverLift"
    ],
    "hero": [
        "city_page_hero_collage_01_ImageTop",
        "city_page_hero_collage_02_ImageMid",
        "city_page_hero_collage_03_ImageBottom",
        "city_page_hero_cta_01_Red",
        "city_page_hero_heading_01_Ink",
        "city_page_hero_intro_01_Muted"
    ],  # + 1 state variant file(s)
    "location": [
        "city_page_location_card_01_Default",
        "city_page_location_card_02_HoverLift"
    ],
    "testimonial": [
        "city_page_testimonial_card_01_Default"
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
        print(f"{section:14} {len(records)} element(s)")
