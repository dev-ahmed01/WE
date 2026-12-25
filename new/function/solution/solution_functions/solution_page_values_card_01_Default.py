"""solution_page_values_card_01_Default — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_values_card_01_Default():
    return {"element": "Value card (plus-marked)", "selector": ".we-enquiry-value",
            "html": '<article class="we-enquiry-value"><svg class="we-value-plus"></svg>'
                    '<h3>Title</h3><p>Copy</p></article>',
            "color": {"fg": COLORS["ink"], "plus": COLORS["red"]}, "box": {"radius": "14px"}}
