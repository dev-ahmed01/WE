"""All-locations (locations landing) template — top-to-bottom section composition.

References the element design functions in all_locations_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in all_locations_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "all_locations"
ELEMENT_COUNT = 12

# section  ->  element design-function names, in render order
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
    ],  # + 1 state variant(s) in all_locations_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("all_locations_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
