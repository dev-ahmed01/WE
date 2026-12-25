"""city_page_hero_intro — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_intro():
    return {"element": "City hero intro paragraph", "selector": ".we-landing-hero .section-intro",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
