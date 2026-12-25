"""home_page_nav_button_04_HoverOnRed — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_button_04_HoverOnRed():
    return {"element": "Primary nav button — hover state", "state_of": "home_page_nav_button_03_Red",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "transform:none; shadow 0 8px 18px rgba(237,32,36,.16); 0.22s ease"}
