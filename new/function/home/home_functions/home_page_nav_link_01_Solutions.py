"""home_page_nav_link_01_Solutions — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_link_01_Solutions():
    return {"element": "Nav link — Solutions", "selector": "nav.nav-links > a",
            "html": '<a href="/workspaces/">Solutions</a>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Poppins", "weight": 500},
            "states": ["home_page_nav_link_05_HoverOnLink"]}
