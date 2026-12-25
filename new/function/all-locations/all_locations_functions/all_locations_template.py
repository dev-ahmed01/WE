"""all_locations page template — top-to-bottom section composition.

Each page element lives in its own file (all_locations_base.py holds shared tokens and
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

PAGE = "all_locations"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "card": [
        "location_page_card_01_WE1001",
        "location_page_card_02_WE1002",
        "location_page_card_03_WE1003",
        "location_page_card_04_WE1004",
        "location_page_card_05_HoverLift"
    ],
    "country": [
        "location_page_country_group_01_Heading"
    ],
    "form": [
        "location_page_form_button_01_Submit",
        "location_page_form_field_01_Name",
        "location_page_form_field_02_Phone"
    ],  # + 1 state variant file(s)
    "hero": [
        "location_page_hero_heading_01_Ink",
        "location_page_hero_intro_01_Muted"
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
