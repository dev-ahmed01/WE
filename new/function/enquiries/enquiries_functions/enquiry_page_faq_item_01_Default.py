"""enquiry_page_faq_item_01_Default — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_faq_item_01_Default():
    return {"element": "FAQ accordion item (#faqs)", "selector": ".we-enquiry-faq details",
            "html": '<details class="faq-item"><summary>Question</summary><p>Answer</p></details>',
            "color": {"fg": COLORS["ink"]}, "states": ["enquiry_page_faq_item_02_Open"]}
