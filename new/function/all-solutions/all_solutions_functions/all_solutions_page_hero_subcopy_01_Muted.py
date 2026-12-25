"""all_solutions_page_hero_subcopy_01_Muted — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_hero_subcopy_01_Muted():
    return {"element": "Hero sub-copy", "selector": "section.solutions-hero p.lede",
            "html": "<p class=\"lede\">Every way to work with Workspace by Emlen — "
                    "pick the space that fits your team.</p>",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
