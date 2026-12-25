"""solution_page_faq_item_01_Default — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_faq_item_01_Default():
    return {"element": "FAQ accordion item (faq-section)", "selector": ".faq-section details",
            "html": '<details class="faq-item"><summary>Question</summary><p>Answer</p></details>',
            "color": {"fg": COLORS["ink"]}, "states": ["solution_page_faq_item_02_Open"]}
