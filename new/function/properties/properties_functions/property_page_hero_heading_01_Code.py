"""property_page_hero_heading_01_Code — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_hero_heading_01_Code():
    return {"element": "Property hero heading — WE code (e.g. 'WE 1001')",
            "selector": "section.we-hero h1",
            "html": '<h1>WE 1001</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
