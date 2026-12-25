"""category_page_testimonial_card_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_testimonial_card_01_Default():
    return {"element": "Testimonial card (section.tm)", "selector": "section.tm blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}
