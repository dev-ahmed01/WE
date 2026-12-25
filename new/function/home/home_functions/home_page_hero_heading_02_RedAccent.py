"""home_page_hero_heading_02_RedAccent — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_hero_heading_02_RedAccent():
    return {"element": "Hero heading, line 2 — 'built for business.' (red accent)",
            "selector": "section.hero h1 .hero-accent",
            "html": '<span class="hero-accent"><span class="wmask"><i style="--d:0.26s">built</i></span> '
                    '<span class="wmask"><i style="--d:0.33s">for</i></span> '
                    '<span class="wmask"><i style="--d:0.40s">business.</i></span></span>',
            "color": {"fg": COLORS["red"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "states": ["home_page_hero_wordmask_03_RevealAnimation"]}
