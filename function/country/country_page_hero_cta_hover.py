"""country_page_hero_cta_hover — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_hero_cta_hover():
    return {"element": "Country hero CTA — hover state", "state_of": "country_page_hero_cta",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
