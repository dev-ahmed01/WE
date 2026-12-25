"""chrome_nav_link_04_AboutUs — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_link_04_AboutUs():
    return {"element": "Nav link — About Us", "selector": "nav.nav-links > a",
            "html": '<a href="#why">About Us</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}
