"""city_page_hero_cta_hover — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_cta_hover():
    return {"element": "City hero CTA — hover state", "state_of": "city_page_hero_cta",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
