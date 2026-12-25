"""properties page template — top-to-bottom section composition.

Each element now lives in its own file (properties_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "properties"
ELEMENT_COUNT = 15

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "property_page_hero_heading_01_Code",
        "property_page_hero_address_01_Muted",
        "property_page_hero_button_01_Red"
    ],  # + 1 state variant file(s)
    "about": [
        "property_page_about_heading_01_Ink",
        "property_page_about_body_01_Muted"
    ],
    "highlight": [
        "property_page_highlight_card_01_SolutionRange",
        "property_page_highlight_card_02_SupportTeam",
        "property_page_highlight_card_03_Community",
        "property_page_highlight_card_04_EmlenApp",
        "property_page_highlight_card_05_HoverLift"
    ],
    "amenity": [
        "property_page_amenity_item_01_Default"
    ],
    "room": [
        "property_page_room_card_01_Default",
        "property_page_room_card_02_HoverLift"
    ],
    "map": [
        "property_page_map_01_Embed"
    ],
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
