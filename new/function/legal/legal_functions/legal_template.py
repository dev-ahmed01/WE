"""Legal page template — top-to-bottom section composition.

References the element design functions in legal_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in legal_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "legal"
ELEMENT_COUNT = 8

# section  ->  element design-function names, in render order
TEMPLATE = {
    "title": [
        "legal_page_title_01_Ink"
    ],
    "updated": [
        "legal_page_updated_01_Muted"
    ],
    "section": [
        "legal_page_section_heading_01_Ink"
    ],
    "subheading": [
        "legal_page_subheading_01_Ink"
    ],
    "paragraph": [
        "legal_page_paragraph_01_Body"
    ],
    "list": [
        "legal_page_list_item_01_Default"
    ],
    "link": [
        "legal_page_link_01_Red",
        "legal_page_link_02_HoverUnderline"
    ],
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("legal_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
