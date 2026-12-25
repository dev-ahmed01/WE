"""category_page_hero_button_hover — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_button_hover():
    return {"element": "Hero red button — hover state", "state_of": "category hero red button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
