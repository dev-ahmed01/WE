"""error_page_cta_button_hover — error page design element. Reference only; not used by the build."""
from error_base import *  # noqa: F401,F403


def error_page_cta_button_hover():
    return {"element": "404 CTA — hover state", "state_of": "error_page_cta_button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
