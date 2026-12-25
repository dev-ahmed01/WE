"""enquiries page template — top-to-bottom section composition.

Each element now lives in its own file (enquiries_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "enquiries"
ELEMENT_COUNT = 19

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "enquiry_page_hero_heading_01_Ink"
    ],
    "form": [
        "enquiry_page_form_heading_01_Ink",
        "enquiry_page_form_field_01_FirstName",
        "enquiry_page_form_field_02_LastName",
        "enquiry_page_form_field_03_WhatsApp",
        "enquiry_page_form_field_04_Email",
        "enquiry_page_form_field_05_TeamSize",
        "enquiry_page_form_field_06_City",
        "enquiry_page_form_field_07_Solution",
        "enquiry_page_form_field_08_Requirements",
        "enquiry_page_form_button_01_Submit",
        "enquiry_page_form_consent_01_Checkbox"
    ],  # + 2 state variant file(s)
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
