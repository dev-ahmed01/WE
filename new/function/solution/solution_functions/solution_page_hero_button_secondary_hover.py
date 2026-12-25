"""solution_page_hero_button_secondary_hover — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_secondary_hover():
    return {"element": "Red CTA — hover state", "state_of": "solution_page_hero_button_secondary",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
