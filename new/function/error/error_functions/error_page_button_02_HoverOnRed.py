"""error_page_button_02_HoverOnRed — error page design element. Reference only; not used by the build."""
from error_base import *  # noqa: F401,F403


def error_page_button_02_HoverOnRed():
    return {"element": "404 CTA — hover state", "state_of": "error_page_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
