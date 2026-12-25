"""location_page_form_button_02_HoverOnRed — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_form_button_02_HoverOnRed():
    return {"element": "Callback submit — hover state", "state_of": "location_page_form_button_01_Submit",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
