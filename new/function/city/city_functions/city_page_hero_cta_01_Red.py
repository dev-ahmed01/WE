"""city_page_hero_cta_01_Red — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_cta_01_Red():
    return {"element": "City hero CTA — explore locations", "selector": ".we-landing-hero a.btn-red",
            "html": '<a class="btn btn-red" href="#city-locations">Explore locations</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["city_page_hero_cta_02_HoverOnRed"]}
