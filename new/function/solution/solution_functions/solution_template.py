"""solution page template — top-to-bottom section composition.

Each element lives in its own file, named by function (solution_base.py holds the
shared tokens/helpers). The nav/header and footer come from the shared chrome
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

PAGE = "solution"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "benefits": [
        "solution_page_benefits_row"
    ],
    "faq": [
        "solution_page_faq_item"
    ],  # + 1 state file(s)
    "hero": [
        "solution_page_hero_button_primary",
        "solution_page_hero_button_secondary",
        "solution_page_hero_heading",
        "solution_page_hero_offer_ticket"
    ],  # + 2 state file(s)
    "options": [
        "solution_page_options_card"
    ],  # + 1 state file(s)
    "steps": [
        "solution_page_steps_card"
    ],
    "values": [
        "solution_page_values_card",
        "solution_page_values_heading"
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
        print(f"{section:16} {len(records)} element(s)")
