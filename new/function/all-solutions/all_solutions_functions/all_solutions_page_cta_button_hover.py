"""all_solutions_page_cta_button_hover — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_cta_button_hover():
    return {"element": "CTA button — hover state", "state_of": "CTA button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
