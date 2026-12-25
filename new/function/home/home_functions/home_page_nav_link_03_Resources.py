"""home_page_nav_link_03_Resources — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_link_03_Resources():
    return {"element": "Nav link — Resources", "selector": "nav.nav-links > a",
            "html": '<a href="/workspaces/#faqs">Resources</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}
