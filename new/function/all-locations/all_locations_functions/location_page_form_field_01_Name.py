"""location_page_form_field_01_Name — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_form_field_01_Name():
    return {"element": "Callback form field — Name", "selector": "form .field input[name=name]",
            "html": '<input type="text" name="name" placeholder="Your name" required>',
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"}}
