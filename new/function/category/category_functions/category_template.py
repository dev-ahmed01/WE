"""Category page template — top-to-bottom section composition.

References the element design functions in category_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in category_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "category"
ELEMENT_COUNT = 18

# section  ->  element design-function names, in render order
TEMPLATE = {
    "hero": [
        "category_page_hero_heading_01_Ink",
        "category_page_hero_intro_01_Muted",
        "category_page_hero_checklist_01_Default",
        "category_page_hero_button_01_Red",
        "category_page_hero_button_02_RedCall"
    ],  # + 1 state variant(s) in category_design
    "benefits": [
        "category_page_benefits_eyebrow_01_Default",
        "category_page_benefits_row_01_Default"
    ],
    "consultation": [
        "category_page_consultation_banner_01_Default",
        "category_page_consultation_button_01_Red",
        "category_page_consultation_offer_01_Ticket"
    ],  # + 1 state variant(s) in category_design
    "steps": [
        "category_page_steps_card_01_Default",
        "category_page_steps_button_01_Red"
    ],
    "locations": [
        "category_page_locations_card_01_Default",
        "category_page_locations_card_02_HoverLift"
    ],
    "testimonial": [
        "category_page_testimonial_card_01_Default"
    ],
    "enquiry": [
        "category_page_enquiry_value_01_Default"
    ],
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("category_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
