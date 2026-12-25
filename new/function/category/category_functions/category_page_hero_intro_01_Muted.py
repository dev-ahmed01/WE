"""category_page_hero_intro_01_Muted — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_intro_01_Muted():
    return {"element": "Category hero intro", "selector": "section.hero-section .hero-intro",
            "color": {"fg": COLORS["muted"]}}
