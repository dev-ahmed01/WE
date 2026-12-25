"""home_page_footer_link_01_HoverOnLink — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_footer_link_01_HoverOnLink():
    return {"element": "Footer link — hover state", "state_of": "footer link",
            "trigger": ":hover", "color": {"fg": COLORS["yellow"]}}
