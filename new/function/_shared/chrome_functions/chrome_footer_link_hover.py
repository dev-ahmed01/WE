"""chrome_footer_link_hover — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_footer_link_hover():
    return {"element": "Footer link — hover state", "state_of": "footer link",
            "trigger": ":hover", "color": {"fg": COLORS["yellow"]}}
