"""country_page_hero_cta_01_Red — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_hero_cta_01_Red():
    return {"element": "Country hero CTA", "selector": ".we-landing-hero a.btn-red",
            "html": '<a class="btn btn-red" href="#cities">Explore cities</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["country_page_hero_cta_02_HoverOnRed"]}
