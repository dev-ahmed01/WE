"""all_solutions page template — top-to-bottom section composition.

Each page element lives in its own file (all_solutions_base.py holds shared tokens and
helpers). The nav/header and footer come from the shared chrome
(_shared/chrome_functions). TEMPLATE lists the element files per section in
render order; page_template() imports each and resolves its design record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_chrome = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), '_shared', 'chrome_functions')
sys.path.insert(0, _chrome)
from chrome_template import FULL_NAV, MINIMAL_HEADER, FOOTER  # noqa: E402  (shared chrome)

PAGE = "all_solutions"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "card": [
        "all_solutions_page_card_01_OfficeSpaces",
        "all_solutions_page_card_02_Coworking",
        "all_solutions_page_card_03_FlexibleOffices",
        "all_solutions_page_card_04_VirtualOffices",
        "all_solutions_page_card_05_MeetingRooms",
        "all_solutions_page_card_06_Managed"
    ],  # + 1 state variant file(s)
    "cta": [
        "all_solutions_page_cta_button_01_Red",
        "all_solutions_page_cta_heading_01_Ink"
    ],  # + 1 state variant file(s)
    "hero": [
        "all_solutions_page_hero_heading_01_Ink",
        "all_solutions_page_hero_subcopy_01_Muted"
    ],
    "footer": FOOTER,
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
