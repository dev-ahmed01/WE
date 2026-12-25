"""country page template — top-to-bottom section composition.

Each element now lives in its own file (country_base.py holds the shared tokens
and helpers). TEMPLATE lists the element files that compose each section in
render order; page_template() imports each one and resolves its design record.
Hover/focus/open state variants have their own files too and are reached from
each element's record. Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "country"
ELEMENT_COUNT = 10

# section  ->  element file/function names, in render order
TEMPLATE = {
    "hero": [
        "country_page_hero_heading_01_Ink",
        "country_page_hero_cta_01_Red"
    ],  # + 1 state variant file(s)
    "benefits": [
        "country_page_benefits_heading_01_Ink",
        "country_page_benefits_card_01_Default",
        "country_page_benefits_card_02_HoverLift"
    ],
    "city": [
        "country_page_city_card_01_Default",
        "country_page_city_card_02_HoverLift"
    ],
    "brochure": [
        "country_page_brochure_button_01_Red"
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
