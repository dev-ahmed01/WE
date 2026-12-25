"""enquiry_page_faq_item_02_Open — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_faq_item_02_Open():
    return {"element": "FAQ item — open state", "state_of": "enquiry_page_faq_item_01_Default",
            "trigger": "[open]", "color": {"marker": COLORS["red"]}}
