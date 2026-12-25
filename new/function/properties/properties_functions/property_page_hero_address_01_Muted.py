"""property_page_hero_address_01_Muted — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_hero_address_01_Muted():
    return {"element": "Property address line", "selector": "section.we-hero .we-hero-address",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
