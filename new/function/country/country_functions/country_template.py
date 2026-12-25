"""Country page template — top-to-bottom section composition.

References the element design functions in country_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in country_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "country"
ELEMENT_COUNT = 10

# section  ->  element design-function names, in render order
TEMPLATE = {
    "hero": [
        "country_page_hero_heading_01_Ink",
        "country_page_hero_cta_01_Red"
    ],  # + 1 state variant(s) in country_design
    "benefits": [
        "country_page_benefits_heading_01_Ink",
        "country_page_benefits_card_01_Default",
        "country_page_benefits_card_02_HoverLift"
    ],
    "city": [
        "country_page_city_card_01_Default",
        "country_page_city_card_02_HoverLift"
    ],
    "brochure": [
        "country_page_brochure_button_01_Red"
    ],  # + 1 state variant(s) in country_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("country_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
