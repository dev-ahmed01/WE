"""city_page_brochure_button_02_HoverOnRed — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_brochure_button_02_HoverOnRed():
    return {"element": "Brochure button — hover state", "state_of": "city_page_brochure_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
