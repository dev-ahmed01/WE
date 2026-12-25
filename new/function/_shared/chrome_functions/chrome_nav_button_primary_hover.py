"""chrome_nav_button_primary_hover — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_button_primary_hover():
    return {"element": "Primary nav button — hover state", "state_of": "chrome_nav_button_primary",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "transform:none; shadow 0 8px 18px rgba(237,32,36,.16); 0.22s ease"}
