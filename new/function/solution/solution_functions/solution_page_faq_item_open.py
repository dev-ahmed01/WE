"""solution_page_faq_item_open — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_faq_item_open():
    return {"element": "FAQ item — open state", "state_of": "solution_page_faq_item",
            "trigger": "[open]", "motion": "chevron rotates; answer expands", "color": {"marker": COLORS["red"]}}
