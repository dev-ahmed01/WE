"""solution_page_hero_heading — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_heading():
    return {"element": "Solution hero heading — e.g. 'One Person Office'",
            "selector": "section.hero-section h1#heroTitle",
            "html": '<h1 id="heroTitle">One Person Office</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
