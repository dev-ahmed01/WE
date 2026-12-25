"""home_page_stories_quote — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_stories_quote():
    return {"element": "Testimonial / story quote card", "selector": "#stories blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}
