"""location_page_form_field_02_Phone — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_form_field_02_Phone():
    return {"element": "Callback form field — Phone", "selector": "form .field input[name=phone]",
            "html": '<input type="tel" name="phone" placeholder="Phone number" required>',
            "box": {"radius": "10px"}}
