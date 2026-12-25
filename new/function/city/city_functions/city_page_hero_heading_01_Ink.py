"""city_page_hero_heading_01_Ink — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_heading_01_Ink():
    return {"element": "City hero heading — 'Workspaces in Bangalore.'",
            "selector": ".we-landing-hero h1",
            "html": '<h1>Workspaces in Bangalore.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Left column ~60% width."}
