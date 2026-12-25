"""home_page_nav_link_05_HoverOnLink — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_link_05_HoverOnLink():
    return {"element": "Nav link — hover / focus state", "state_of": "nav link",
            "trigger": ":hover, :focus-visible",
            "color": {"fg": COLORS["red"]}, "note": "Text shifts to brand red; underline grows."}
