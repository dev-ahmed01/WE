"""all_locations page template — top-to-bottom section composition.

Each element now lives in its own file (all_locations_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "all_locations"
ELEMENT_COUNT = 12

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "location_page_hero_heading_01_Ink",
        "location_page_hero_intro_01_Muted"
    ],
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
        "location_page_form_field_01_Name",
        "location_page_form_field_02_Phone",
        "location_page_form_button_01_Submit"
    ],  # + 1 state variant file(s)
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
