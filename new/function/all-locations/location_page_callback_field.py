"""location_page_callback_field — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_callback_field():
    return {"element": "Callback form field (one per input)", "selector": "form .field input[name=name]",
            "html": '<input type="text" name="name" placeholder="Your name" required>',
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"}}
