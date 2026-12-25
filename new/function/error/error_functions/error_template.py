"""Error page template — top-to-bottom section composition.

References the element design functions in error_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in error_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "error"
ELEMENT_COUNT = 4

# section  ->  element design-function names, in render order
TEMPLATE = {
    "heading": [
        "error_page_heading_01_Ink"
    ],
    "message": [
        "error_page_message_01_Muted"
    ],
    "button": [
        "error_page_button_01_Red"
    ],  # + 1 state variant(s) in error_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("error_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
