"""location_page_callback_submit_hover — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_callback_submit_hover():
    return {"element": "Callback submit — hover state", "state_of": "location_page_callback_submit",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
