"""error page template — top-to-bottom section composition.

Each element lives in its own file, named by function (error_base.py holds the
shared tokens/helpers). The nav/header and footer come from the shared chrome
(_shared/chrome_functions). TEMPLATE lists the element files per section in
render order; page_template() imports each and resolves its design record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "error"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "cta": [
        "error_page_cta_button"
    ],  # + 1 state file(s)
    "heading": [
        "error_page_heading"
    ],
    "message": [
        "error_page_message"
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
        print(f"{section:16} {len(records)} element(s)")
