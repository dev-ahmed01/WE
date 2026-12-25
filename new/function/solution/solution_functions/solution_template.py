"""solution page template — top-to-bottom section composition.

Each element now lives in its own file (solution_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "solution"
ELEMENT_COUNT = 14

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "solution_page_hero_heading_01_Ink",
        "solution_page_hero_offer_01_Ticket",
        "solution_page_hero_button_01_RedCall",
        "solution_page_hero_button_02_Yellow"
    ],  # + 2 state variant file(s)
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
