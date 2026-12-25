"""properties page template — top-to-bottom section composition.

Each page element lives in its own file (properties_base.py holds shared tokens and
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

PAGE = "properties"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "nav": FULL_NAV, # header.we-nav on properties, same elements
    "about": [
        "property_page_about_body_01_Muted",
        "property_page_about_heading_01_Ink"
    ],
    "amenity": [
        "property_page_amenity_item_01_Default"
    ],
    "hero": [
        "property_page_hero_address_01_Muted",
        "property_page_hero_button_01_Red",
        "property_page_hero_heading_01_Code"
    ],  # + 1 state variant file(s)
    "highlight": [
        "property_page_highlight_card_01_SolutionRange",
        "property_page_highlight_card_02_SupportTeam",
        "property_page_highlight_card_03_Community",
        "property_page_highlight_card_04_EmlenApp",
        "property_page_highlight_card_05_HoverLift"
    ],
    "map": [
        "property_page_map_01_Embed"
    ],
    "room": [
        "property_page_room_card_01_Default",
        "property_page_room_card_02_HoverLift"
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
