"""solution_page_hero_button_04_HoverOnRed — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_04_HoverOnRed():
    return {"element": "Red CTA — hover state", "state_of": "solution_page_hero_button_01_RedCall",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
