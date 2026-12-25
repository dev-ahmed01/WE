"""home page template — top-to-bottom section composition.

Each page element lives in its own file (home_base.py holds shared tokens and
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

PAGE = "home"

# section  ->  element file/function names, in render order
TEMPLATE = {
    "nav": FULL_NAV,
    "amenity": [
        "home_page_amenity_pill_01_Wifi",
        "home_page_amenity_pill_02_Power",
        "home_page_amenity_pill_03_AirCon",
        "home_page_amenity_pill_04_Reception",
        "home_page_amenity_pill_05_TeaCoffee",
        "home_page_amenity_pill_06_Parking",
        "home_page_amenity_pill_07_Printer",
        "home_page_amenity_pill_08_Meeting"
    ],  # + 1 state variant file(s)
    "clientele": [
        "home_page_clientele_logo_01_Asego",
        "home_page_clientele_logo_02_Docpulse",
        "home_page_clientele_logo_03_SemanticWebTech",
        "home_page_clientele_logo_04_Skaas",
        "home_page_clientele_logo_05_GPSTEK",
        "home_page_clientele_logo_06_UpMdn",
        "home_page_clientele_logo_07_Ambition",
        "home_page_clientele_logo_08_AirborneVisa",
        "home_page_clientele_logo_09_UltraBiochem",
        "home_page_clientele_logo_10_Usha",
        "home_page_clientele_logo_11_Diamond",
        "home_page_clientele_logo_12_OrnateSolar",
        "home_page_clientele_logo_13_HoverColor"
    ],
    "findfit": [
        "home_page_findfit_card_01_Default",
        "home_page_findfit_card_02_HoverLift"
    ],
    "hero": [
        "home_page_hero_heading_01_Ink",
        "home_page_hero_heading_02_RedAccent",
        "home_page_hero_subtitle_01_Muted",
        "home_page_hero_wordmask_03_RevealAnimation"
    ],
    "section": [
        "home_page_section_heading_01_Why"
    ],
    "stories": [
        "home_page_stories_quote_01_Default"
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
