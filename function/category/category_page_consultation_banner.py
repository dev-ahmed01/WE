"""category_page_consultation_banner — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_consultation_banner():
    return {"element": "Consultation banner", "selector": ".lm-section .lm-banner",
            "color": {"bg": COLORS["surface"], "fg": COLORS["ink"]}, "box": {"radius": "20px"}}
