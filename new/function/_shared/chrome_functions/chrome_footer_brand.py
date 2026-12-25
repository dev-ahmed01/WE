"""chrome_footer_brand — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_footer_brand():
    return {"element": "Footer panel 0 — brand + blurb", "selector": "#we-footer-panel-0",
            "color": {"bg": COLORS["ink"], "fg": COLORS["white"]}}
