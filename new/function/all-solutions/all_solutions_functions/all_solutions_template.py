"""all_solutions page template — top-to-bottom section composition.

Each element now lives in its own file (all_solutions_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "all_solutions"
ELEMENT_COUNT = 16

# section  ->  element file/function names, in render order
TEMPLATE = {
    "nav": [
        "all_solutions_page_nav_logo_01_Default",
        "all_solutions_page_nav_button_01_Red"
    ],  # + 1 state variant file(s)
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
    ],  # + 1 state variant file(s)
    "cta": [
        "all_solutions_page_cta_heading_01_Ink",
        "all_solutions_page_cta_button_01_Red"
    ],  # + 1 state variant file(s)
    "footer": [
        "all_solutions_page_footer_panel_01_Ink"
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
