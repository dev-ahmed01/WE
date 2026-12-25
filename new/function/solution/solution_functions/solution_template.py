"""Solution page template — top-to-bottom section composition.

References the element design functions in solution_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in solution_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "solution"
ELEMENT_COUNT = 14

# section  ->  element design-function names, in render order
TEMPLATE = {
    "hero": [
        "solution_page_hero_heading_01_Ink",
        "solution_page_hero_offer_01_Ticket",
        "solution_page_hero_button_01_RedCall",
        "solution_page_hero_button_02_Yellow"
    ],  # + 2 state variant(s) in solution_design
    "values": [
        "solution_page_values_heading_01_RedAccent",
        "solution_page_values_card_01_Default"
    ],
    "benefits": [
        "solution_page_benefits_row_01_Default"
    ],
    "options": [
        "solution_page_options_card_01_Default",
        "solution_page_options_card_02_HoverLift"
    ],
    "steps": [
        "solution_page_steps_card_01_Default"
    ],
    "faq": [
        "solution_page_faq_item_01_Default"
    ],  # + 1 state variant(s) in solution_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("solution_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
