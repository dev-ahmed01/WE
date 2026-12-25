"""category_page_steps_card_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_steps_card_01_Default():
    return {"element": "How-it-works step card", "selector": ".steps-section .hs-card",
            "html": '<li class="hs-step" data-step="1"><article class="hs-card">'
                    '<span class="hs-step-num">01</span><h3>Heading</h3><p>Copy</p></article></li>',
            "color": {"bg": COLORS["white"], "num": COLORS["red"]}, "box": {"radius": "16px"}}
