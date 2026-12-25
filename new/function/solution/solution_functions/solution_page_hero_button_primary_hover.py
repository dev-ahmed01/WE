"""solution_page_hero_button_primary_hover — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_primary_hover():
    return {"element": "Yellow CTA — hover state", "state_of": "solution_page_hero_button_primary",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": "#E5A600", "fg": COLORS["ink"]}, "motion": "0.22s ease"}
