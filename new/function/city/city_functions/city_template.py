"""city page template — top-to-bottom section composition.

Each element now lives in its own file (city_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "city"
ELEMENT_COUNT = 17

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "city_page_hero_heading_01_Ink",
        "city_page_hero_intro_01_Muted",
        "city_page_hero_cta_01_Red",
        "city_page_hero_collage_01_ImageTop",
        "city_page_hero_collage_02_ImageMid",
        "city_page_hero_collage_03_ImageBottom"
    ],  # + 1 state variant file(s)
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
    ],  # + 1 state variant file(s)
    "testimonial": [
        "city_page_testimonial_card_01_Default"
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
