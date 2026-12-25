"""solution_page_hero_button_03_HoverOnYellow — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_03_HoverOnYellow():
    return {"element": "Yellow CTA — hover state", "state_of": "solution_page_hero_button_02_Yellow",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": "#E5A600", "fg": COLORS["ink"]}, "motion": "0.22s ease"}
