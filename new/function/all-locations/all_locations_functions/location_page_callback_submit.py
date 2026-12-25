"""location_page_callback_submit — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_callback_submit():
    r = button_record("Request a callback", "btn-red", href="#")
    r["element"] = "Callback submit button (.callback-btn)"
    r["selector"] = "button.callback-btn"
    r["html"] = '<button type="submit" class="callback-btn">Request a callback</button>'
    r["states"] = ["location_page_callback_submit_hover"]
    return r
