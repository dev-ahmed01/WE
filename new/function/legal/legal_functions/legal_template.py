"""legal page template — top-to-bottom section composition.

Each element now lives in its own file (legal_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "legal"
ELEMENT_COUNT = 8

# section  ->  element file/function names, in render order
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
    out = []
    for section, names in TEMPLATE.items():
        out.append((section, [getattr(importlib.import_module(n), n)() for n in names]))
    return out


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
