"""Enquiries page template — top-to-bottom section composition.

References the element design functions in enquiries_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in enquiries_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "enquiries"
ELEMENT_COUNT = 19

# section  ->  element design-function names, in render order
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
    ],  # + 2 state variant(s) in enquiries_design
    "about": [
        "enquiry_page_about_block_01_Default"
    ],
    "clientele": [
        "enquiry_page_clientele_logo_01_Default",
        "enquiry_page_clientele_logo_02_HoverColor"
    ],
    "faq": [
        "enquiry_page_faq_item_01_Default"
    ],  # + 1 state variant(s) in enquiries_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("enquiries_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
