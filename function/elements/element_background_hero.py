"""element_background_hero — shared element (hero background). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_background_hero():
    return background_record("Hero section", "navigation",
                             ".hero, .hero-section",
                             "radial-gradient(ellipse at 8% 24%, rgba(255,185,0,.065), transparent 54%) , #fff",
                             note="sections.css --we-section-hero; warm wash marking the top of a page.")
