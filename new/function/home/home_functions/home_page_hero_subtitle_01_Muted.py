"""home_page_hero_subtitle_01_Muted — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_hero_subtitle_01_Muted():
    return {"element": "Hero subtitle",
            "html": '<p class="lead">Coworking, private offices and meeting rooms, ready wherever your business takes you.</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
