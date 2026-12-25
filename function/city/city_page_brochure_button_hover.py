"""city_page_brochure_button_hover — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_brochure_button_hover():
    return {"element": "Brochure button — hover state", "state_of": "city_page_brochure_button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
