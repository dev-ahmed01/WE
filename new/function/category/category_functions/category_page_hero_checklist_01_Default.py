"""category_page_hero_checklist_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_checklist_01_Default():
    return {"element": "Hero 3-item checklist", "selector": "section.hero-section ul.highlights > li",
            "html": '<ul class="highlights"><li>Flexible terms</li><li>Fully managed</li><li>Prime locations</li></ul>',
            "color": {"fg": COLORS["ink"], "tick": COLORS["red"]}}
