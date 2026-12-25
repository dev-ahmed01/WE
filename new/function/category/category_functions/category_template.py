"""category page template — top-to-bottom section composition.

Each page element lives in its own file (category_base.py holds shared tokens and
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

PAGE = "category"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "benefits": [
        "category_page_benefits_eyebrow_01_Default",
        "category_page_benefits_row_01_Default"
    ],
    "consultation": [
        "category_page_consultation_banner_01_Default",
        "category_page_consultation_button_01_Red",
        "category_page_consultation_offer_01_Ticket"
    ],  # + 1 state variant file(s)
    "enquiry": [
        "category_page_enquiry_value_01_Default"
    ],
    "hero": [
        "category_page_hero_button_01_Red",
        "category_page_hero_button_02_RedCall",
        "category_page_hero_checklist_01_Default",
        "category_page_hero_heading_01_Ink",
        "category_page_hero_intro_01_Muted"
    ],  # + 1 state variant file(s)
    "locations": [
        "category_page_locations_card_01_Default",
        "category_page_locations_card_02_HoverLift"
    ],
    "steps": [
        "category_page_steps_button_01_Red",
        "category_page_steps_card_01_Default"
    ],
    "testimonial": [
        "category_page_testimonial_card_01_Default"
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
