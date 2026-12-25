"""Shared chrome — the nav + footer every page composes.

FULL_NAV        -> header.nav (home; header.we-nav on properties, same elements)
MINIMAL_HEADER  -> header.legal-original, logo only (content pages)
FOOTER          -> the universal footer (every page but 404).

Each chrome element lives in its own file (chrome_base.py holds the shared
tokens). resolve() imports the files and returns their design records.
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FULL_NAV = [
    "chrome_nav_logo_01_Default",
    "chrome_nav_link_01_Solutions",
    "chrome_nav_link_02_Locations",
    "chrome_nav_link_03_Resources",
    "chrome_nav_link_04_AboutUs",
    "chrome_nav_button_01_Line",
    "chrome_nav_button_03_Red",
]  # + chrome_nav_link_05_HoverOnLink, chrome_nav_button_02/04 hover state files

MINIMAL_HEADER = ["chrome_header_minimal_01_LogoOnly"]

FOOTER = [
    "chrome_footer_panel_01_Brand",
    "chrome_footer_panel_02_Solutions",
    "chrome_footer_panel_03_Locations",
    "chrome_footer_panel_04_Company",
    "chrome_footer_panel_05_Legal",
]  # + chrome_footer_link_01_HoverOnLink state file


def resolve(names):
    """Import each chrome element file and return its design record."""
    return [getattr(importlib.import_module(n), n)() for n in names]


if __name__ == "__main__":
    for group, names in (("FULL_NAV", FULL_NAV), ("MINIMAL_HEADER", MINIMAL_HEADER),
                         ("FOOTER", FOOTER)):
        print(f"{group:14} {len(names)} element(s)")
