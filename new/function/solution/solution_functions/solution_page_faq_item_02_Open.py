"""solution_page_faq_item_02_Open — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_faq_item_02_Open():
    return {"element": "FAQ item — open state", "state_of": "solution_page_faq_item_01_Default",
            "trigger": "[open]", "motion": "chevron rotates; answer expands", "color": {"marker": COLORS["red"]}}
