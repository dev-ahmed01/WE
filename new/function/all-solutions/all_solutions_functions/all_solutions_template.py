"""All-solutions (solutions landing) template — top-to-bottom section composition.

References the element design functions in all_solutions_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in all_solutions_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "all_solutions"
ELEMENT_COUNT = 16

# section  ->  element design-function names, in render order
TEMPLATE = {
    "nav": [
        "all_solutions_page_nav_logo_01_Default",
        "all_solutions_page_nav_button_01_Red"
    ],  # + 1 state variant(s) in all_solutions_design
    "hero": [
        "all_solutions_page_hero_heading_01_Ink",
        "all_solutions_page_hero_subcopy_01_Muted"
    ],
    "card": [
        "all_solutions_page_card_01_OfficeSpaces",
        "all_solutions_page_card_02_Coworking",
        "all_solutions_page_card_03_FlexibleOffices",
        "all_solutions_page_card_04_VirtualOffices",
        "all_solutions_page_card_05_MeetingRooms",
        "all_solutions_page_card_06_Managed"
    ],  # + 1 state variant(s) in all_solutions_design
    "cta": [
        "all_solutions_page_cta_heading_01_Ink",
        "all_solutions_page_cta_button_01_Red"
    ],  # + 1 state variant(s) in all_solutions_design
    "footer": [
        "all_solutions_page_footer_panel_01_Ink"
    ],
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("all_solutions_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
