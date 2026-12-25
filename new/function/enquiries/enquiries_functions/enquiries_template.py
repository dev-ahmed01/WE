"""enquiries page template — top-to-bottom section composition.

Each page element lives in its own file (enquiries_base.py holds shared tokens and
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

PAGE = "enquiries"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "about": [
        "enquiry_page_about_block_01_Default"
    ],
    "clientele": [
        "enquiry_page_clientele_logo_01_Default",
        "enquiry_page_clientele_logo_02_HoverColor"
    ],
    "faq": [
        "enquiry_page_faq_item_01_Default"
    ],  # + 1 state variant file(s)
    "form": [
        "enquiry_page_form_button_01_Submit",
        "enquiry_page_form_consent_01_Checkbox",
        "enquiry_page_form_field_01_FirstName",
        "enquiry_page_form_field_02_LastName",
        "enquiry_page_form_field_03_WhatsApp",
        "enquiry_page_form_field_04_Email",
        "enquiry_page_form_field_05_TeamSize",
        "enquiry_page_form_field_06_City",
        "enquiry_page_form_field_07_Solution",
        "enquiry_page_form_field_08_Requirements",
        "enquiry_page_form_heading_01_Ink"
    ],  # + 2 state variant file(s)
    "hero": [
        "enquiry_page_hero_heading_01_Ink"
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
