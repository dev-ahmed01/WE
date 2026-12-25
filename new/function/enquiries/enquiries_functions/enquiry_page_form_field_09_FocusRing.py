"""enquiry_page_form_field_09_FocusRing — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_field_09_FocusRing():
    return {"element": "Form field — focus state", "state_of": "enquiry form field",
            "trigger": ":focus-visible", "color": {"border": COLORS["red"], "ring": "rgba(237,32,36,.16)"}}
