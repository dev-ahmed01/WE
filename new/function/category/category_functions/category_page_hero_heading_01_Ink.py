"""category_page_hero_heading_01_Ink — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_heading_01_Ink():
    return {"element": "Category hero heading — e.g. 'Coworking'",
            "selector": "section.hero-section h1",
            "html": '<h1 id="heroTitle">Coworking</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
