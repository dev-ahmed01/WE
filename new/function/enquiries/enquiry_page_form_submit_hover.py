"""enquiry_page_form_submit_hover — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_submit_hover():
    return {"element": "Enquiry submit — hover state", "state_of": "enquiry_page_form_submit",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
