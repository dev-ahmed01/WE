"""enquiry_page_form_consent_01_Checkbox — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_consent_01_Checkbox():
    return {"element": "Consent checkbox", "selector": "#enquiry-form input[type=checkbox]",
            "html": '<label><input type="checkbox" required> I agree to be contacted.</label>',
            "color": {"accent": COLORS["red"]}}
