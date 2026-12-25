"""enquiry_page_clientele_logo_hover — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_clientele_logo_hover():
    return {"element": "Clientele logo — hover state", "state_of": "enquiry_page_clientele_logo",
            "trigger": ":hover", "motion": "greyscale→full colour"}
