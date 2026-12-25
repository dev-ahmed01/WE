"""country_page_hero_cta_02_HoverOnRed — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_hero_cta_02_HoverOnRed():
    return {"element": "Country hero CTA — hover state", "state_of": "country_page_hero_cta_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
