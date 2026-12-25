"""property_page_about_body_01_Muted — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_about_body_01_Muted():
    return {"element": "About body copy", "selector": "#property-about p",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
