"""home_page_hero_wordmask — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_hero_wordmask():
    return {"element": "Hero word-mask reveal (shared animation)",
            "state_of": "hero headings",
            "mechanism": ".wmask clips each word; <i style='--d'> staggers the rise-in per word.",
            "motion": "translateY reveal, staggered by --d (0.15s..0.40s)."}
