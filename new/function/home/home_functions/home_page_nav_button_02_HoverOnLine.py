"""home_page_nav_button_02_HoverOnLine — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_button_02_HoverOnLine():
    return {"element": "Secondary nav button — hover state", "state_of": "home_page_nav_button_01_Line",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["surface"], "fg": COLORS["ink"]},
            "border": "1px solid " + COLORS["line"]}
