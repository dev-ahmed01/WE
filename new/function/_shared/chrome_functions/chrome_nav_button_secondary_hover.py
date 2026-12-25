"""chrome_nav_button_secondary_hover — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_button_secondary_hover():
    return {"element": "Secondary nav button — hover state", "state_of": "chrome_nav_button_secondary",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["surface"], "fg": COLORS["ink"]},
            "border": "1px solid " + COLORS["line"]}
