"""Shared chrome — the nav + footer every page composes.

FULL_NAV        -> header.nav (home; header.we-nav on properties, same elements)
MINIMAL_HEADER  -> header.legal-original, logo only (content pages)
FOOTER          -> the universal footer (every page but 404).
Reference only — not imported by the build.
"""
import importlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FULL_NAV = [
    "chrome_nav_logo",
    "chrome_nav_link",            # one per menu item
    "chrome_nav_button_secondary",
    "chrome_nav_button_primary",
]  # + chrome_nav_link_hover, chrome_nav_button_*_hover state files

MINIMAL_HEADER = ["chrome_header_minimal"]

FOOTER = [
    "chrome_footer_brand",
    "chrome_footer_link_column",  # one per link group
]  # + chrome_footer_link_hover state file


def resolve(names):
    return [getattr(importlib.import_module(n), n)() for n in names]


if __name__ == "__main__":
    for g, names in (("FULL_NAV", FULL_NAV), ("MINIMAL_HEADER", MINIMAL_HEADER), ("FOOTER", FOOTER)):
        print(f"{g:14} {len(names)} element(s)")
