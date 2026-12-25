"""location_page_hero_heading — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_hero_heading():
    return {"element": "Page heading — 'Find a workspace near you.'",
            "selector": "section .lc h1",
            "html": '<h1>Find a workspace near you.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
