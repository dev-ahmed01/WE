"""chrome_nav_link_02_Locations — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_link_02_Locations():
    return {"element": "Nav link — Locations", "selector": "nav.nav-links > a",
            "html": '<a href="#locations">Locations</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}
