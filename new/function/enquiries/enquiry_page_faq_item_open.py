"""enquiry_page_faq_item_open — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_faq_item_open():
    return {"element": "FAQ item — open state", "state_of": "enquiry_page_faq_item",
            "trigger": "[open]", "color": {"marker": COLORS["red"]}}
