"""error page template — top-to-bottom section composition.

Each page element lives in its own file (error_base.py holds shared tokens and
helpers). The nav/header and footer come from the shared chrome
(_shared/chrome_functions). TEMPLATE lists the element files per section in
render order; page_template() imports each and resolves its design record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "error"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "button": [
        "error_page_button_01_Red"
    ],  # + 1 state variant file(s)
    "heading": [
        "error_page_heading_01_Ink"
    ],
    "message": [
        "error_page_message_01_Muted"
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
