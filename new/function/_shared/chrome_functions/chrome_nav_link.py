"""chrome_nav_link — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_link():
    return {"element": "Primary nav link (one per menu item)", "selector": "nav.nav-links > a",
            "html": '<a href="/workspaces/">Solutions</a>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Poppins", "weight": 500},
            "states": ["chrome_nav_link_hover"]}
