"""chrome_footer_link_column — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_footer_link_column():
    return {"element": "Footer link column (one per link group)", "selector": "#we-footer-panel-1",
            "color": {"fg": COLORS["white"]}}
