"""home_page_hero_heading_01_Ink — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_hero_heading_01_Ink():
    return {"element": "Hero heading, line 1 — 'Office spaces,'",
            "selector": "section.hero h1",
            "html": '<span class="wmask"><i style="--d:0.15s">Office spaces,</i></span>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "states": ["home_page_hero_wordmask_03_RevealAnimation"]}
