"""category_page_benefits_eyebrow_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_benefits_eyebrow_01_Default():
    return {"element": "Benefits eyebrow label", "selector": ".bn-section .eyebrow",
            "html": '<div class="eyebrow">BENEFITS</div>',
            "color": {"fg": COLORS["red"]}, "type": {"weight": 600, "tracking": "wide"}}
