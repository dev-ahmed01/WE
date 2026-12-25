"""Home page template — top-to-bottom section composition.

References the element design functions in home_design.py, grouped by the
section they belong to, in render order. Hover/focus/open state variants stay
defined in home_design.py and are reached from each element's own record.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAGE = "home"
ELEMENT_COUNT = 46

# section  ->  element design-function names, in render order
TEMPLATE = {
    "nav": [
        "home_page_nav_logo_01_Default",
        "home_page_nav_link_01_Solutions",
        "home_page_nav_link_02_Locations",
        "home_page_nav_link_03_Resources",
        "home_page_nav_link_04_AboutUs",
        "home_page_nav_button_01_Line",
        "home_page_nav_button_03_Red"
    ],  # + 3 state variant(s) in home_design
    "hero": [
        "home_page_hero_heading_01_Ink",
        "home_page_hero_heading_02_RedAccent",
        "home_page_hero_subtitle_01_Muted",
        "home_page_hero_wordmask_03_RevealAnimation"
    ],
    "amenity": [
        "home_page_amenity_pill_01_Wifi",
        "home_page_amenity_pill_02_Power",
        "home_page_amenity_pill_03_AirCon",
        "home_page_amenity_pill_04_Reception",
        "home_page_amenity_pill_05_TeaCoffee",
        "home_page_amenity_pill_06_Parking",
        "home_page_amenity_pill_07_Printer",
        "home_page_amenity_pill_08_Meeting"
    ],  # + 1 state variant(s) in home_design
    "section": [
        "home_page_section_heading_01_Why"
    ],
    "findfit": [
        "home_page_findfit_card_01_Default",
        "home_page_findfit_card_02_HoverLift"
    ],
    "stories": [
        "home_page_stories_quote_01_Default"
    ],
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
    "footer": [
        "home_page_footer_panel_01_Brand",
        "home_page_footer_panel_02_Solutions",
        "home_page_footer_panel_03_Locations",
        "home_page_footer_panel_04_Company",
        "home_page_footer_panel_05_Legal"
    ],  # + 1 state variant(s) in home_design
}


def page_template():
    """Resolve the template into [(section, [design_record, ...]), ...]."""
    d = importlib.import_module("home_design")
    return [(s, [getattr(d, n)() for n in names]) for s, names in TEMPLATE.items()]


if __name__ == "__main__":
    for section, records in page_template():
        print(f"{section:14} {len(records)} element(s)")
