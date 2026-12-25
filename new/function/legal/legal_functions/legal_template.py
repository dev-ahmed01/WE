"""legal page template — top-to-bottom section composition.

Each page element lives in its own file (legal_base.py holds shared tokens and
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

PAGE = "legal"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "link": [
        "legal_page_link_01_Red",
        "legal_page_link_02_HoverUnderline"
    ],
    "list": [
        "legal_page_list_item_01_Default"
    ],
    "paragraph": [
        "legal_page_paragraph_01_Body"
    ],
    "section": [
        "legal_page_section_heading_01_Ink"
    ],
    "subheading": [
        "legal_page_subheading_01_Ink"
    ],
    "title": [
        "legal_page_title_01_Ink"
    ],
    "updated": [
        "legal_page_updated_01_Muted"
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
