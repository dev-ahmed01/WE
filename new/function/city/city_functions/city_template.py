"""City page template — top-to-bottom section composition.

References the element design functions in city_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in city_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "city"
ELEMENT_COUNT = 17

# section  ->  element design-function names, in render order
TEMPLATE = {
    "hero": [
        "city_page_hero_heading_01_Ink",
        "city_page_hero_intro_01_Muted",
        "city_page_hero_cta_01_Red",
        "city_page_hero_collage_01_ImageTop",
        "city_page_hero_collage_02_ImageMid",
        "city_page_hero_collage_03_ImageBottom"
    ],  # + 1 state variant(s) in city_design
    "category": [
        "city_page_category_card_01_ManagedOffice",
        "city_page_category_card_02_Coworking",
        "city_page_category_card_03_MeetingRoom",
        "city_page_category_card_04_VirtualOffice",
        "city_page_category_card_05_HoverLift"
    ],
    "location": [
        "city_page_location_card_01_Default",
        "city_page_location_card_02_HoverLift"
    ],
    "brochure": [
        "city_page_brochure_button_01_Red"
    ],  # + 1 state variant(s) in city_design
    "testimonial": [
        "city_page_testimonial_card_01_Default"
    ],
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("city_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
