"""enquiry_page_clientele_logo_02_HoverColor — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_clientele_logo_02_HoverColor():
    return {"element": "Clientele logo — hover state", "state_of": "enquiry_page_clientele_logo_01_Default",
            "trigger": ":hover", "motion": "greyscale→full colour"}
