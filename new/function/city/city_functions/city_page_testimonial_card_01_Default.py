"""city_page_testimonial_card_01_Default — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_testimonial_card_01_Default():
    return {"element": "Testimonial card (section.tm)", "selector": "section.tm blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}
