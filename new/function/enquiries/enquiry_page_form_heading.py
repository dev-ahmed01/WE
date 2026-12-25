"""enquiry_page_form_heading — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_heading():
    return {"element": "Form heading — 'Enquire about an office'", "selector": "#enquiry-form h2",
            "color": {"fg": COLORS["ink"]}}
