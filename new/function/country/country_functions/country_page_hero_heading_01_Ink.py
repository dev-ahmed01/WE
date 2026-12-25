"""country_page_hero_heading_01_Ink — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_hero_heading_01_Ink():
    return {"element": "Country hero heading — 'Flexible workspaces in India.'",
            "selector": ".we-landing-hero h1",
            "html": '<h1>Flexible workspaces in India.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Same split hero design as the city page (left 60% text, right collage)."}
