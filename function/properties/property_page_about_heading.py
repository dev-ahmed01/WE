"""property_page_about_heading — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_about_heading():
    return {"element": "About heading — 'About WE1001'", "selector": "#property-about h2",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
