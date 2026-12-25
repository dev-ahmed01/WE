"""enquiry_page_form_button_02_HoverOnRed — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_button_02_HoverOnRed():
    return {"element": "Enquiry submit — hover state", "state_of": "enquiry_page_form_button_01_Submit",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
