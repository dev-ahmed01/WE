"""enquiries page template — top-to-bottom section composition.

Each element lives in its own file, named by function (enquiries_base.py holds the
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

PAGE = "enquiries"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "header": MINIMAL_HEADER,
    "about": [
        "enquiry_page_about_block"
    ],
    "clientele": [
        "enquiry_page_clientele_logo"
    ],  # + 1 state file(s)
    "faq": [
        "enquiry_page_faq_item"
    ],  # + 1 state file(s)
    "form": [
        "enquiry_page_form_consent_checkbox",
        "enquiry_page_form_field",
        "enquiry_page_form_heading",
        "enquiry_page_form_submit"
    ],  # + 2 state file(s)
    "hero": [
        "enquiry_page_hero_heading"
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
