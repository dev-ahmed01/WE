"""all_solutions_page_nav_button_02_HoverOnRed — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_nav_button_02_HoverOnRed():
    return {"element": "Nav CTA — hover state", "state_of": "nav button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "note": "Lifts with the red CTA shadow."}
