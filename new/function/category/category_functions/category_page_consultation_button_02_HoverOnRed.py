"""category_page_consultation_button_02_HoverOnRed — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_consultation_button_02_HoverOnRed():
    return {"element": "Consultation CTA — hover state", "state_of": "category_page_consultation_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
